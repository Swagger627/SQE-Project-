<#
Phase 05 browser tooling (run from the repository root in PowerShell; the Weblate stack must be up).

  ./scripts/browser.ps1 test [-Args '...']   Playwright use-case, usability and accessibility tests (tests/team/browser/)
                                             results in out/browser/ (JUnit, HTML report, 1920x1080 screenshots)
  ./scripts/browser.ps1 test -Desktop        the same tests in a real, maximized Microsoft Edge window on this Windows
                                             desktop; every screenshot is a capture of the whole screen
                                             (scripts/capture-screen.ps1). The laptop must not be used meanwhile.
  ./scripts/browser.ps1 lighthouse           Lighthouse audits of the main W1/W2 screens (out/browser/lighthouse/)

The tests run in the image sqe-weblate-browser:1.65.1 (docker/browser/Dockerfile: the pinned Playwright image plus
package-lock.json) on the stack's network, against http://weblate:8080. The test code is mounted read-only; the
synthetic accounts file is mounted read-only at /secrets and never printed. After a run the SQE fixture is reset
to its baseline (scripts/sqe_fixture.py reset).
#>
param(
    [Parameter(Mandatory)][ValidateSet('test', 'lighthouse')][string]$Command,
    [string]$Args = '',
    [switch]$Desktop
)
$ErrorActionPreference = 'Continue'
$repo = (Resolve-Path "$PSScriptRoot/..").Path
$image = 'sqe-weblate-browser:1.65.1'

if ($Desktop -and $Command -eq 'test') {
    # Real Windows desktop: Node and Microsoft Edge on this machine (dependencies from package-lock.json)
    $suite = Join-Path $repo 'tests/team/browser'
    Push-Location $suite
    if (-not (Test-Path node_modules)) { npm ci --no-audit --no-fund 2>&1 | ForEach-Object { "$_" } }
    $env:SQE_DESKTOP = '1'; $env:SQE_WEBLATE_URL = 'http://127.0.0.1:8080'; $env:SQE_REPO = $repo
    $env:SQE_ACCOUNTS = Join-Path $repo 'local/sqe-accounts.env'; $env:SQE_OUT = Join-Path $repo 'out/browser'
    $env:SQE_AUTH_DIR = Join-Path $env:TEMP 'sqe-auth'
    # keep the display on during the run (an idle laptop locks itself and the capture is refused); per-process,
    # released when this script ends, no Windows setting is changed
    Add-Type -Namespace Sqe -Name Power -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
    [Sqe.Power]::SetThreadExecutionState([uint32]2147483651) | Out-Null   # ES_CONTINUOUS | ES_SYSTEM_REQUIRED | ES_DISPLAY_REQUIRED
    & cmd /c "npx playwright test $Args"
    $status = $LASTEXITCODE
    Remove-Item -Recurse -Force $env:SQE_AUTH_DIR -ErrorAction SilentlyContinue   # session cookies are not kept
    'SQE_DESKTOP', 'SQE_WEBLATE_URL', 'SQE_REPO', 'SQE_ACCOUNTS', 'SQE_OUT', 'SQE_AUTH_DIR' | ForEach-Object { Remove-Item "Env:$_" }
    Pop-Location
    python -I -B (Join-Path $repo 'scripts/sqe_fixture.py') reset | Select-Object -Last 1
    exit $status
}

docker image inspect $image *> $null
if ($LASTEXITCODE -ne 0) {
    docker build -t $image -f (Join-Path $repo 'docker/browser/Dockerfile') (Join-Path $repo 'tests/team/browser') 2>&1 | ForEach-Object { "$_" }
    if ($LASTEXITCODE -ne 0) { throw 'browser image build failed' }
}
New-Item -ItemType Directory -Force (Join-Path $repo 'out/browser') | Out-Null
# mount point of the tmpfs below: the suite is mounted read-only, so the folder must exist before the container starts
# (on a fresh checkout, e.g. in CI, the git-ignored node_modules folder does not exist yet)
New-Item -ItemType Directory -Force (Join-Path $repo 'tests/team/browser/node_modules') | Out-Null
$common =@('run', '--rm', '--network', 'sqe-weblate_default', '--shm-size', '1g',
    '-v', "${repo}/tests/team/browser:/opt/sqe/suite:ro", '--tmpfs', '/opt/sqe/suite/node_modules', '-v', "${repo}/out:/work/out",
    '-v', "${repo}/local/sqe-accounts.env:/secrets/sqe-accounts.env:ro", '-v', "${repo}:/work/repo:ro",
    '-e', 'SQE_WEBLATE_URL=http://weblate:8080', '-e', "SQE_A11Y_LABEL=$env:SQE_A11Y_LABEL", '-e', "SQE_PROXY=$env:SQE_PROXY",
    '-w', '/opt/sqe', $image)
switch ($Command) {
    # xvfb-run: a 1920x1080 virtual screen for the headed browser and the full-screen evidence screenshots
    'test' { docker @($common + @('sh', '-c', "xvfb-run -a -s '-screen 0 1920x1080x24' npx playwright test -c suite/playwright.config.js $Args")) }
    'lighthouse' { docker @($common + @('node', 'suite/lighthouse/run-lighthouse.js')) }
}
$status = $LASTEXITCODE
# the browser edits leave pending file writes in Weblate: the fixture reset commits them and restores the baseline
python -I -B (Join-Path $repo 'scripts/sqe_fixture.py') reset | Select-Object -Last 1
exit $status
