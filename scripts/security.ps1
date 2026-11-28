<#
Phase 06 defensive security tooling (run from the repository root in PowerShell; the Weblate stack must be up).
Results go to out/security/; the curated copies are in evidence/phase06/. docs/security-testing.md explains them.

  ./scripts/security.ps1 controls      SC-01..SC-07 control checks (tests/team/security, pytest in the test image)
  ./scripts/security.ps1 zap-baseline  OWASP ZAP baseline: spider + passive scan of http://weblate:8080 as an
                                       anonymous visitor (no attacks)
  ./scripts/security.ps1 zap-flows     ZAP as a passive proxy while the whole Playwright suite runs signed in
                                       (W1/W2 as translator and reviewer); ZAP records and scans, never attacks
  ./scripts/security.ps1 audit         pip-audit of the Python packages installed in the pinned Weblate image

After every command the SQE fixture is reset. The anonymous API throttle and the per-address login lockout that the
scans and SC-06 use up are cleared in the cache (keys weblate:1:throttle_anon_*, *ratelimit-ip-login-*), so later
tests start from Weblate's normal limits; nothing else in the cache is touched.
#>
param([Parameter(Mandatory)][ValidateSet('controls', 'zap-baseline', 'zap-flows', 'audit')][string]$Command)
$ErrorActionPreference = 'Continue'
$repo = (Resolve-Path "$PSScriptRoot/..").Path
$out = Join-Path $repo 'out/security'
New-Item -ItemType Directory -Force $out | Out-Null
# pinned tool images (digests recorded in docs/environment.md §7)
$zap = 'zaproxy/zap-stable@sha256:9624669db72f54d86c4b46a7064518bd9bf79d8c61a4c31befa9923489f328af'   # ZAP 2.17.0
$python = 'python:3.13-slim@sha256:168d3a5d10f2152f8e8d77b6843ac82c22a846cfefeef7afdf9aa630404e82a7'
$pipAudit = 'pip-audit==2.10.0'
$network = 'sqe-weblate_default'

function Clear-Limits {
    foreach ($pattern in 'weblate:1:throttle_anon_*', '*ratelimit-ip-login-*') {
        $keys = docker exec sqe-weblate-cache-1 valkey-cli -n 1 --scan --pattern $pattern
        foreach ($k in $keys) { if ($k) { docker exec sqe-weblate-cache-1 valkey-cli -n 1 DEL $k | Out-Null } }
        "cache: cleared $(@($keys | Where-Object { $_ }).Count) key(s) matching $pattern"
    }
}

function Reset-Fixture { python -I -B (Join-Path $repo 'scripts/sqe_fixture.py') reset | Select-Object -Last 1 }

switch ($Command) {
    'controls' {
        Remove-Item (Join-Path $out 'controls.jsonl') -ErrorAction SilentlyContinue
        $cmd = '/app/venv/bin/python -m pytest -c tests/team/security/pytest.ini -p no:cacheprovider --junitxml=out/security/junit_controls.xml -rA -v tests/team/security'
        docker run --rm --network $network -v "${repo}:/work" -w /work -e SQE_WEBLATE_URL=http://weblate:8080 `
            -e PYTHONDONTWRITEBYTECODE=1 sqe-weblate-test:2026.11.2 sh -c $cmd
        $status = $LASTEXITCODE
        # configuration review: the effective settings of the running container (Windows PowerShell 5.1 prefixes
        # U+FEFF when it pipes text to a program, so the script is stripped of it inside the container)
        Get-Content (Join-Path $repo 'tests/team/security/effective_settings.py') -Raw |
            docker exec -i sqe-weblate-weblate-1 weblate shell -c 'import sys; exec(sys.stdin.read().lstrip(chr(0xfeff)))' 2>$null |
            Where-Object { $_ -like 'SQE_SETTING *' } |
            ForEach-Object { $_.Substring(12) } | Tee-Object (Join-Path $out 'effective_settings.txt')
    }
    'zap-baseline' {
        $dir = Join-Path $out 'zap-baseline'
        New-Item -ItemType Directory -Force $dir | Out-Null
        # -m 3: spider for up to 3 minutes; -j: also the AJAX spider is off (static pages only); -I: warnings do not fail
        docker run --rm --network $network -v "${dir}:/zap/wrk:rw" -u zap $zap `
            zap-baseline.py -t http://weblate:8080/ -m 3 -I -r zap_baseline.html -J zap_baseline.json -w zap_baseline.md
        $status = $LASTEXITCODE
    }
    'zap-flows' {
        $dir = Join-Path $out 'zap-flows'
        New-Item -ItemType Directory -Force $dir | Out-Null
        docker rm -f sqe-zap *> $null
        # API on loopback only, no API key needed there; the proxy is reachable only on the stack's network
        docker run -d --name sqe-zap --network $network -p 127.0.0.1:8090:8090 -u zap $zap zap.sh -daemon `
            -host 0.0.0.0 -port 8090 -config api.disablekey=true -config 'api.addrs.addr.name=.*' -config api.addrs.addr.regex=true | Out-Null
        $t0 = Get-Date
        while ($true) {
            try { Invoke-RestMethod 'http://127.0.0.1:8090/JSON/core/view/version/' -TimeoutSec 5 | Out-Null; break } catch { }
            if (((Get-Date) - $t0).TotalSeconds -gt 180) { throw 'ZAP did not start' }
            Start-Sleep 3
        }
        "ZAP $((Invoke-RestMethod 'http://127.0.0.1:8090/JSON/core/view/version/').version) ready"
        $env:SQE_PROXY = 'http://sqe-zap:8090'
        & (Join-Path $PSScriptRoot 'browser.ps1') test 2>&1 | Tee-Object (Join-Path $dir 'playwright_run.txt') | Select-Object -Last 8
        $status = $LASTEXITCODE
        Remove-Item Env:SQE_PROXY
        while ([int](Invoke-RestMethod 'http://127.0.0.1:8090/JSON/pscan/view/recordsToScan/').recordsToScan -gt 0) { Start-Sleep 2 }
        $msgs = (Invoke-RestMethod 'http://127.0.0.1:8090/JSON/core/view/numberOfMessages/?baseurl=http://weblate:8080').numberOfMessages
        "ZAP recorded $msgs requests to http://weblate:8080"
        Invoke-WebRequest -UseBasicParsing 'http://127.0.0.1:8090/OTHER/core/other/htmlreport/' -OutFile (Join-Path $dir 'zap_flows.html')
        Invoke-WebRequest -UseBasicParsing 'http://127.0.0.1:8090/OTHER/core/other/jsonreport/' -OutFile (Join-Path $dir 'zap_flows.json')
        Invoke-WebRequest -UseBasicParsing 'http://127.0.0.1:8090/OTHER/core/other/mdreport/' -OutFile (Join-Path $dir 'zap_flows.md')
        docker rm -f sqe-zap | Out-Null
    }
    'audit' {
        $dir = Join-Path $out 'audit'
        New-Item -ItemType Directory -Force $dir | Out-Null
        # the exact installed distributions of the running, pinned Weblate image
        docker exec sqe-weblate-weblate-1 /app/venv/bin/python -c "import importlib.metadata as m; print('\n'.join(sorted(f'{d.metadata[\""Name\""]}=={d.version}' for d in m.distributions())))" |
            Set-Content -Encoding ascii (Join-Path $dir 'weblate_installed.txt')
        "installed distributions: $((Get-Content (Join-Path $dir 'weblate_installed.txt')).Count)"
        $cmd = "pip install --quiet --disable-pip-version-check $pipAudit && pip-audit --version && " +
            'pip-audit --no-deps --disable-pip --progress-spinner off -r /audit/weblate_installed.txt -f json -o /audit/pip_audit.json; ' +
            'pip-audit --no-deps --disable-pip --progress-spinner off -r /audit/weblate_installed.txt --desc on -f columns -o /audit/pip_audit.txt; ' +
            'pip-audit --no-deps --disable-pip --progress-spinner off -r /audit/weblate_installed.txt -f columns; echo "pip-audit exit $?"'
        docker run --rm -v "${dir}:/audit" $python sh -c $cmd
        $status = 0
    }
}
Clear-Limits
Reset-Fixture
exit $status
