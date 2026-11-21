<#
.SYNOPSIS
  Seed, restore, verify or test the SQE API fixture against the running InvenTree stack.

.DESCRIPTION
  Runs inside the existing test image (sqe-inventree-test:1.7.3) on the Docker network of the
  application stack, so nothing is installed on Windows. The container reaches the app at
  http://inventree-server:8000. Admin credentials come from local/sqe-test.env (ignored; copy it
  from tests/team/api/sqe-test.env.example). Generated test-user passwords are kept in
  local/sqe-test-accounts.env (ignored). Test output goes to out/api/ (ignored).

.PARAMETER Command
  health  - container health and API status
  seed    - create missing roles/users/records, then restore the fixture baseline
  restore - restore the fixture baseline only (allocations, stock quantities, build state)
  verify  - print the fixture state; exit code 1 if it is not at the baseline
  selfcheck - drive BO9002 to issued, completed and cancelled (one at a time) and check restore after each
  test    - run tests/team/api with JUnit XML and observations in out/api/

.EXAMPLE
  ./scripts/run_api_tests.ps1 health
  ./scripts/run_api_tests.ps1 seed
  ./scripts/run_api_tests.ps1 test
#>
param([ValidateSet('health', 'seed', 'restore', 'verify', 'selfcheck', 'test')][string]$Command = 'test')

$ErrorActionPreference = 'Stop'
$repo = Split-Path -Parent $PSScriptRoot
$envFile = Join-Path $repo 'local/sqe-test.env'

if ($Command -eq 'health') {
    docker ps --filter name=inventree --format '{{.Names}}  {{.Status}}'
    try { $r = Invoke-WebRequest -UseBasicParsing -Uri 'http://localhost/api/' -TimeoutSec 15; "API http://localhost/api/ -> $($r.StatusCode)" }
    catch { "API http://localhost/api/ -> FAILED: $($_.Exception.Message)"; exit 1 }
    exit 0
}

if (-not (Test-Path $envFile)) { throw "Missing $envFile - copy tests/team/api/sqe-test.env.example and fill it in." }
New-Item -ItemType Directory -Force (Join-Path $repo 'out/api') | Out-Null

$inner = switch ($Command) {
    'test' { 'python -m pytest -c tests/team/api/pytest.ini -p no:django -p no:cacheprovider --junitxml=out/api/junit.xml -rA tests/team/api' }
    default { "python tests/team/api/sqe_fixture.py $Command" }
}

docker run --rm --network inventree_default -v "${repo}:/work" -w /work `
    --env-file $envFile -e SQE_BASE_URL=http://inventree-server:8000 -e PYTHONDONTWRITEBYTECODE=1 `
    sqe-inventree-test:1.7.3 sh -c $inner
exit $LASTEXITCODE
