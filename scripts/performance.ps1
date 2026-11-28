<#
Phase 06 performance and recovery tooling (run from the repository root in PowerShell; the Weblate stack must be up).
docs/performance-recovery.md explains the design and the results.

  ./scripts/performance.ps1 k6         RC-03: k6 save latency, 1 user twice and 5 users twice (each 10 s warm-up +
                                       60 s judged steady state); the fixture is reset before every run. Results in
                                       out/perf/ (k6 console output, summary export, raw JSON metrics).
  ./scripts/performance.ps1 recovery   NF-REC-01/02 (NFR-04): the database or the cache is stopped during a save,
                                       then restarted; pytest on this machine (tests/team/recovery), JUnit in
                                       out/recovery/junit.xml. Needs local/venv-phase06 (created on first use).

The translator's token is handed to k6 through the environment of the docker command, never on the command line or
in a file, and is never printed.
#>
param(
    [Parameter(Mandatory)][ValidateSet('k6', 'recovery')][string]$Command,
    [string[]]$Runs = @('1u-run1', '1u-run2', '5u-run1', '5u-run2')
)
$ErrorActionPreference = 'Continue'
$repo = (Resolve-Path "$PSScriptRoot/..").Path
$k6 = 'grafana/k6@sha256:3d8e5c7f1d53ec59408c2ffbd9943602a0985ffcbd4a2430ec00f3ffca89796e'   # k6 v2.4.0
$fixture = Join-Path $repo 'scripts/sqe_fixture.py'

function Reset-Fixture { python -I -B $fixture reset | Select-Object -Last 1 }

switch ($Command) {
    'k6' {
        $out = Join-Path $repo 'out/perf'
        New-Item -ItemType Directory -Force $out | Out-Null
        $ids = python -I -B -c "import sys; sys.path.insert(0, r'$repo\scripts'); import sqe_fixture as fx; a = fx.Api(fx.read_env(fx.ACCOUNTS)['ADMIN_TOKEN']); print(','.join(str(u['id']) for s, u in sorted(fx.units(a).items())))"
        $env:K6_TOKEN = ((Get-Content (Join-Path $repo 'local/sqe-accounts.env')) | Where-Object { $_ -like 'SQE_TRANSLATOR_TOKEN=*' }).Split('=', 2)[1]
        $results = @()
        foreach ($run in $Runs) {
            $vus = [int]($run -replace 'u-.*$', '')
            "=== $run ($vus user(s)) ==="
            Reset-Fixture
            docker run --rm --network sqe-weblate_default -v "${repo}/tests/team/perf:/scripts:ro" -v "${out}:/out" `
                -e K6_TOKEN -e "VUS=$vus" -e "UNIT_IDS=$ids" -e BASE=http://weblate:8080 $k6 run --no-color `
                --summary-export "/out/${run}_summary.json" --out "json=/out/${run}_raw.json" /scripts/k6_save_translation.js 2>&1 |
                Tee-Object (Join-Path $out "${run}_console.txt")
            $m = (Get-Content (Join-Path $out "${run}_summary.json") -Raw | ConvertFrom-Json).metrics
            $d = $m.'http_req_duration{phase:steady}'; $f = $m.'http_req_failed{phase:steady}'
            # requests in the steady phase: every request is either a failure (passes) or not (fails) of this rate
            $n = [int]$f.passes + [int]$f.fails
            $limit = if ($vus -eq 1) { 500 } else { 1000 }
            $row = [pscustomobject]@{ run = $run; users = $vus; steady_requests = $n; per_second = [math]::Round($n / 60, 2)
                median_ms = [math]::Round($d.med, 1); p90_ms = [math]::Round($d.'p(90)', 1); p95_ms = [math]::Round($d.'p(95)', 1)
                max_ms = [math]::Round($d.max, 1); failures_pct = [math]::Round(100 * $f.value, 2); limit_p95_ms = $limit
                verdict = $(if ($d.'p(95)' -le $limit -and $f.value -lt 0.01 -and $n -gt 0) { 'PASS' } else { 'FAIL' }) }
            $results += $row
            "SQE RESULT " + (($row.PSObject.Properties | ForEach-Object { "$($_.Name)=$($_.Value)" }) -join ' ')
        }
        Remove-Item Env:K6_TOKEN
        $results | ConvertTo-Json | Set-Content -Encoding UTF8 (Join-Path $out 'k6_results.json')
        $results | Format-Table -AutoSize | Out-String -Width 200
        Reset-Fixture
    }
    'recovery' {
        $venv = Join-Path $repo 'local/venv-phase06'
        if (-not (Test-Path "$venv/Scripts/python.exe")) {
            python -m venv $venv
            & "$venv/Scripts/python.exe" -m pip install --quiet --disable-pip-version-check pytest==9.2.0
        }
        New-Item -ItemType Directory -Force (Join-Path $repo 'out/recovery') | Out-Null
        & "$venv/Scripts/python.exe" -B -m pytest -c (Join-Path $repo 'tests/team/recovery/pytest.ini') -p no:cacheprovider `
            --junitxml=out/recovery/junit.xml -rA -v (Join-Path $repo 'tests/team/recovery')
        $status = $LASTEXITCODE
        Reset-Fixture
        exit $status
    }
}
