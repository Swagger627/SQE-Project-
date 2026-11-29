<#
Real full-screen screenshots (1920x1080) of earlier phases' results, for the final report.

  ./scripts/evidence-shots.ps1 [-Only p03-01,p04-03]   all shots, or only the listed ids

Each shot either runs a command live in a NEW Windows Terminal window (wt -w new, own title, so no other terminal
tab can appear) and captures it when the command has finished, or opens a page in a NEW Microsoft Edge window with a
throwaway profile in an InPrivate window (no sign-in, sync, extensions, bookmarks or history) and captures it. scripts/capture-screen.ps1 refuses to
capture unless that window is in front. The laptop must not be used during the run. Output: out/evidence-shots/.
Nothing is edited after capture; captions are written in the phase documents.
#>
param([string[]]$Only = @())
$ErrorActionPreference = 'Continue'
$repo = (Resolve-Path "$PSScriptRoot/..").Path
$out = Join-Path $repo 'out/evidence-shots'
$profileDir = Join-Path $env:TEMP 'sqe-evidence-edge'
$edge = 'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
$capture = Join-Path $PSScriptRoot 'capture-screen.ps1'
New-Item -ItemType Directory -Force $out | Out-Null
# keep the display on while this script runs (an idle laptop otherwise locks itself mid-run and the capture is
# refused); per-process request, released when the script ends, no Windows setting is changed
Add-Type -Namespace Sqe -Name Power -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
[Sqe.Power]::SetThreadExecutionState([uint32]2147483651) | Out-Null   # ES_CONTINUOUS | ES_SYSTEM_REQUIRED | ES_DISPLAY_REQUIRED
$fileRoot = 'file:///' + (($repo -replace '\\', '/') -replace ' ', '%20')   # the repository path contains a space

# Kind 'term': Command runs in the repository root; the window shows its output. Kind 'web': Url opens in Edge.
$shots = @(
    @{ Id = 'p01-01-stack-health'; Kind = 'term'; Title = 'P01 Weblate stack'; Command = '[Console]::OutputEncoding = [Text.Encoding]::UTF8; ./scripts/weblate.ps1 health; Get-Content upstream/BASELINE.md -TotalCount 12 -Encoding UTF8' }
    @{ Id = 'p01-02-upstream-online'; Kind = 'term'; Title = 'P01 source integrity'; Command = 'python scripts/verify_upstream.py --online' }
    @{ Id = 'p01-03-fixture-seed-reset'; Kind = 'term'; Title = 'P01 fixture'; Command = 'python scripts/sqe_fixture.py seed | Select-Object -First 1; python scripts/sqe_fixture.py reset | Select-Object -Last 40' }
    @{ Id = 'p03-01-api-suite-run'; Kind = 'term'; Title = 'P03 API test suite'; Command = './scripts/weblate.ps1 test-api' }
    @{ Id = 'p03-02-generator'; Kind = 'term'; Title = 'P03 test-data generator'; Command = '[Console]::OutputEncoding = [Text.Encoding]::UTF8; $env:PYTHONIOENCODING = ''utf-8''; python tests/team/api/generate_cases.py | Select-Object -First 9; git -c core.autocrlf=false diff --stat --exit-code tests/team/api/generated; "regenerated cases.json identical to the committed file: $($LASTEXITCODE -eq 0)"' }
    @{ Id = 'p03-03-constraint-demo'; Kind = 'term'; Title = 'P03 two-constraint demo'; Command = 'python tests/team/api/openapi/make_constraint_demo.py out/constraint-demo; $env:SQE_CASES_FILE=''out/constraint-demo/cases.demo.json''; ./scripts/weblate.ps1 test-api -PytestArgs "-k ''test_generated_case and (check- or hard- or enum-12)''"; $env:SQE_CASES_FILE=$null' }
    @{ Id = 'p03-04-dc01-put'; Kind = 'term'; Title = 'P03 DC-01'; Command = './scripts/weblate.ps1 test-api -PytestArgs "-k dc01"' }
    @{ Id = 'p03-05-api-coverage'; Kind = 'term'; Title = 'P03 API coverage'; Command = '(Get-Content evidence/phase03/08_api_coverage.md) | Select-Object -Skip ((Get-Content evidence/phase03/08_api_coverage.md | Select-String -Pattern ''## 2\.'' | Select-Object -First 1).LineNumber - 1)' }
    @{ Id = 'p04-01-whitebox-run'; Kind = 'term'; Title = 'P04 white-box tests'; Command = '$o = ./scripts/whitebox.ps1 test *>&1; $o; ''''; ''pytest summary of this run:''; ($o | Select-String -Pattern ''=+ .*passed.* =+'' | Select-Object -Last 1).Line' }
    @{ Id = 'p04-02-mcdc-run'; Kind = 'term'; Title = 'P04 MCC and MC-DC'; Command = './scripts/whitebox.ps1 quick -PytestArgs ''-k mcdc -rA -p no:warnings''' }
    @{ Id = 'p04-03-coverage-html'; Kind = 'web'; Title = 'white-box coverage'; Url = "$fileRoot/evidence/phase04/09_coverage_html/index.html" }
    @{ Id = 'p04-04-cfg-f15'; Kind = 'web'; Title = 'CFG of F15'; Url = "$fileRoot/docs/img/cfg-f15.svg" }
    @{ Id = 'p04-05-mutation-final'; Kind = 'term'; Title = 'P04 mutation'; Command = './tests/team/mutation/final_score.ps1' }
    @{ Id = 'p04-06-sonar-overview'; Kind = 'web'; Title = 'Summary'; Url = 'http://127.0.0.1:9000/summary/overall?id=sqe-weblate' }
    @{ Id = 'p04-07-sonar-issues'; Kind = 'web'; Title = 'Issues'; Url = 'http://127.0.0.1:9000/project/issues?id=sqe-weblate&issueStatuses=OPEN%2CCONFIRMED' }
    @{ Id = 'p04-08-sonar-gate'; Kind = 'web'; Title = 'Sonar way'; Url = 'http://127.0.0.1:9000/quality_gates/show/Sonar%20way' }
    @{ Id = 'p06-01-security-controls'; Kind = 'term'; Title = 'P06 security controls'; Command = './scripts/security.ps1 controls' }
    @{ Id = 'p06-02-zap-baseline'; Kind = 'web'; Title = 'ZAP Scanning Report'; Url = "$fileRoot/evidence/phase06/zap/zap_baseline.html" }
    @{ Id = 'p06-03-zap-flows'; Kind = 'web'; Title = 'ZAP Scanning Report'; Url = "$fileRoot/evidence/phase06/zap/zap_flows.html" }
    @{ Id = 'p06-04-pip-audit'; Kind = 'term'; Title = 'P06 dependency audit'; Command = './scripts/security.ps1 audit' }
    @{ Id = 'p06-05-k6-results'; Kind = 'term'; Title = 'P06 k6 results'; Command = '[Console]::OutputEncoding = [Text.Encoding]::UTF8; ''Saved console output of the official run 5u-run2 (out of four), then the table of all four runs:''; Get-Content evidence/phase06/perf/5u-run2_console.txt -Encoding UTF8 | Select-Object -Skip 16 | Where-Object { $_ -match ''\S'' }; Get-Content evidence/phase06/perf/k6_results.json -Raw | ConvertFrom-Json | Format-Table -AutoSize' }
    @{ Id = 'p06-06-recovery'; Kind = 'term'; Title = 'P06 recovery test'; Command = './scripts/performance.ps1 recovery' }
    @{ Id = 'p04-09-sonar-f15-complexity'; Kind = 'web'; Title = 'Issues'; Url = 'http://127.0.0.1:9000/project/issues?id=sqe-weblate-complexity&files=upstream%2Fweblate%2Fweblate%2Ftrans%2Fvalidators.py&issueStatuses=OPEN%2CCONFIRMED&open=90ef0ee3-fd5e-48de-95a6-87f53358a03e' }
    # Phase 07: real GitHub pages of the public repository (signed out, InPrivate), and the protection state from the API
    @{ Id = 'p07-01-main-run-green'; Kind = 'web'; Title = 'SQE-Project-'; Url = 'https://github.com/Swagger627/SQE-Project-/actions/runs/46255042714' }
    @{ Id = 'p07-02-coverage-gate'; Kind = 'term'; Title = 'P07 coverage gate'; Command = './scripts/ci/ci_evidence.ps1 log -Title ''main run 46255042714, job White-box tests and coverage gate'' -Path (Get-ChildItem evidence/phase07/ci/run-46255042714-main/logs/White_box*).FullName -Pattern ''Run bash scripts/ci/ci.sh whitebox|xfailed|^\| |^Name +Stmts|^TOTAL|COVERAGE GATE''' }
    @{ Id = 'p07-03-mutation-gate-pass'; Kind = 'term'; Title = 'P07 mutation gate'; Command = './scripts/ci/ci_evidence.ps1 log -Title ''main run 46255042714, job Mutation gate'' -Path (Get-ChildItem evidence/phase07/ci/run-46255042714-main/logs/Mutation_gate*).FullName -Pattern ''^# CI|^\||Mutation score|Executed mutants|PASS:|FAIL:|MUTATION GATE''' }
    @{ Id = 'p07-04-sonar-gate'; Kind = 'term'; Title = 'P07 SonarQube gate'; Command = './scripts/ci/ci_evidence.ps1 log -Title ''main run 46255042714, job SonarQube analysis and quality gate'' -Path (Get-ChildItem evidence/phase07/ci/run-46255042714-main/logs/SonarQube*).FullName -Pattern ''gate condition|SonarQube is up|== quality gate|^\s+(OK|ERROR) |resolved as|SONARQUBE QUALITY GATE|EXECUTION SUCCESS|analysis task''' }
    @{ Id = 'p07-05-pr1-run-blocked'; Kind = 'web'; Title = 'SQE-Project-'; Url = 'https://github.com/Swagger627/SQE-Project-/actions/runs/46256066435' }
    @{ Id = 'p07-06-pr1-mutation-gate-fail'; Kind = 'term'; Title = 'P07 blocked PR'; Command = './scripts/ci/ci_evidence.ps1 log -Title ''PR 1 run 46256066435, job White-box tests and coverage gate'' -Path (Get-ChildItem evidence/phase07/ci/run-46256066435-pr1-blocked/logs/White_box*).FullName -Pattern ''xfailed|COVERAGE GATE''; ''''; ./scripts/ci/ci_evidence.ps1 log -Title ''PR 1 run 46256066435 (commit 0d5610b), job Mutation gate'' -Path (Get-ChildItem evidence/phase07/ci/run-46256066435-pr1-blocked/logs/Mutation_gate*).FullName -Pattern ''^# CI|^\||Mutation score|Executed mutants|PASS:|FAIL:|MUTATION GATE|##\[error\]''' }
    @{ Id = 'p07-07-branch-protection'; Kind = 'term'; Title = 'P07 branch protection'; Command = './scripts/ci/ci_evidence.ps1 protection' }
    @{ Id = 'p07-08-pr10-commits'; Kind = 'web'; Title = 'SQE-Project-'; Url = 'https://github.com/Swagger627/SQE-Project-/pull/10/commits' }
    @{ Id = 'p07-09-pr10-before-fix-fail'; Kind = 'term'; Title = 'P07 fix PR before'; Command = './scripts/ci/ci_evidence.ps1 log -Title ''PR 10 run 46256204841 (commit a62a584, regression tests without the fix), job Patched application'' -Path (Get-ChildItem evidence/phase07/ci/run-46256204841-pr10-before-fix/logs/Patched*).FullName -Pattern ''patches applied|identical to the pinned|^FAILED|^E +assert|^E +where|failed,|test_dc02.py:\d+: |test_unit_save.py:\d+: |##\[error\]''' }
    @{ Id = 'p07-10-pr10-after-fix-pass'; Kind = 'term'; Title = 'P07 fix PR after'; Command = './scripts/ci/ci_evidence.ps1 log -Title ''PR 10 run 46257445024 (commit 83dee55, with the fix), job Patched application'' -Path (Get-ChildItem evidence/phase07/ci/run-46257445024-pr10-after-fix/logs/Patched*).FullName -Pattern ''applying|patches applied|^[-+] {8}self.original_state|PASSED .*(dc02|original_state)|SKIPPED|passed''' }
    @{ Id = 'p07-11-issues'; Kind = 'web'; Title = 'SQE-Project-'; Url = 'https://github.com/Swagger627/SQE-Project-/issues?q=is%3Aissue' }
)

function Close-Window($title) {
    Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowTitle -and $_.MainWindowTitle.Contains($title) } |
        ForEach-Object { $_.CloseMainWindow() | Out-Null }
}

foreach ($shot in $shots) {
    if ($Only.Count -and $Only -notcontains $shot.Id) { continue }
    $file = Join-Path $out "$($shot.Id).png"
    Remove-Item $file -ErrorAction SilentlyContinue   # so "captured" below can only report this run's capture
    if ($shot.Kind -eq 'term') {
        $done = Join-Path $out "$($shot.Id).done"
        $log = Join-Path $out "$($shot.Id).txt"        # the same run's full text output, kept with the screenshot
        Remove-Item $done -ErrorAction SilentlyContinue
        $script = Join-Path $env:TEMP "$($shot.Id).ps1"
        Set-Content -Encoding utf8 -Path $script -Value @"
`$host.UI.RawUI.WindowTitle = '$($shot.Title)'
Set-Location '$repo'
Write-Host 'PS $repo> $($shot.Command -replace "'","''")' -ForegroundColor Yellow
& { $($shot.Command) } *>&1 | Tee-Object -FilePath '$log'
Set-Content -Path '$done' -Value done
"@
        Start-Process wt.exe -ArgumentList @('-w', 'new', '--size', '238,54', '--pos', '0,0', '--title', "`"$($shot.Title)`"", '--suppressApplicationTitle', 'powershell', '-NoExit', '-ExecutionPolicy', 'Bypass', '-File', "`"$script`"")
        $t0 = Get-Date
        while (-not (Test-Path $done) -and ((Get-Date) - $t0).TotalMinutes -lt 15) { Start-Sleep -Seconds 2 }
        Start-Sleep -Seconds 2
        & powershell -NoProfile -ExecutionPolicy Bypass -File $capture -Path $file -Title $shot.Title -Process WindowsTerminal
        Close-Window $shot.Title
        Remove-Item $script, $done -ErrorAction SilentlyContinue
    } else {
        Remove-Item -Recurse -Force $profileDir -ErrorAction SilentlyContinue   # fresh profile: no restore prompt, no history
        Start-Process $edge -ArgumentList @("--user-data-dir=`"$profileDir`"", '--no-first-run', '--no-default-browser-check', '--inprivate', '--disable-extensions', '--hide-crash-restore-bubble', '--window-position=0,0', '--window-size=1920,1080', '--new-window', $shot.Url)
        Start-Sleep -Seconds 8
        & powershell -NoProfile -ExecutionPolicy Bypass -File $capture -Path $file -Title $shot.Title -Process msedge
        Get-CimInstance Win32_Process -Filter "Name='msedge.exe'" | Where-Object { $_.CommandLine -like "*sqe-evidence-edge*" } |
            ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
        Start-Sleep -Seconds 2
    }
    "$($shot.Id): $(if (Test-Path $file) { 'captured' } else { 'NOT captured' })"
}
