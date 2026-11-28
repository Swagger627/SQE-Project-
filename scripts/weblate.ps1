<#
SQE Weblate environment wrapper (run from the repository root in PowerShell).

  ./scripts/weblate.ps1 init     create local/weblate.env with random secrets (once; never overwrites)
  ./scripts/weblate.ps1 up       start the stack and wait until Weblate answers
  ./scripts/weblate.ps1 health   container status + API check
  ./scripts/weblate.ps1 seed     create/repair the SQE project, component, users and roles (idempotent)
  ./scripts/weblate.ps1 verify   check the fixture is at its baseline (exit 1 if not)
  ./scripts/weblate.ps1 reset    restore the SQE fixture to its baseline, then verify
  ./scripts/weblate.ps1 down     stop the stack (data is kept)
  ./scripts/weblate.ps1 test-api [-PytestArgs '...']
                                 run tests/team/api in the test image (built if missing) against the running stack;
                                 JUnit to out/api/junit.xml
#>
param(
    [Parameter(Mandatory)][ValidateSet('init', 'up', 'health', 'seed', 'verify', 'reset', 'down', 'test-api')][string]$Command,
    [string]$PytestArgs = ''
)
# Not 'Stop': Windows PowerShell 5.1 turns docker's progress output on stderr into errors; exit codes are checked instead.
$ErrorActionPreference = 'Continue'
$repo = (Resolve-Path "$PSScriptRoot/..").Path
$compose = Join-Path $repo 'deploy/weblate/docker-compose.yml'
$envFile = Join-Path $repo 'local/weblate.env'

function Test-Api {
    try { (Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:8080/api/' -TimeoutSec 10).StatusCode -eq 200 } catch { $false }
}

switch ($Command) {
    'init' {
        if (Test-Path $envFile) { "local/weblate.env already exists (not changed)"; break }
        New-Item -ItemType Directory -Force (Split-Path $envFile) | Out-Null
        $text = Get-Content (Join-Path $repo 'deploy/weblate/environment.example') -Raw
        while ($text -match 'CHANGE_ME') {
            $secret = -join ((48..57) + (65..90) + (97..122) | Get-Random -Count 32 | ForEach-Object { [char]$_ })
            $text = ([regex]'CHANGE_ME').Replace($text, $secret, 1)
        }
        Set-Content -Path $envFile -Value $text -Encoding ascii -NoNewline
        "created local/weblate.env (secrets not shown)"
    }
    'up' {
        if (-not (Test-Path $envFile)) { throw 'run ./scripts/weblate.ps1 init first' }
        docker compose -f $compose up -d 2>&1 | ForEach-Object { "$_" }
        if ($LASTEXITCODE -ne 0) { throw "docker compose up failed (exit $LASTEXITCODE)" }
        $t0 = Get-Date
        while (-not (Test-Api)) {
            if (((Get-Date) - $t0).TotalSeconds -gt 600) { throw 'Weblate did not answer on http://127.0.0.1:8080/api/ within 10 minutes' }
            Start-Sleep 5
        }
        "Weblate is up: http://127.0.0.1:8080/ ($([int]((Get-Date) - $t0).TotalSeconds) s)"
    }
    'health' {
        docker compose -f $compose ps --format 'table {{.Service}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}'
        if (Test-Api) { 'API http://127.0.0.1:8080/api/ -> 200' } else { 'API http://127.0.0.1:8080/api/ -> NOT REACHABLE'; exit 1 }
    }
    'down' { docker compose -f $compose stop }
    'test-api' {
        $image = 'sqe-weblate-test:2026.11.2'
        docker image inspect $image *> $null
        if ($LASTEXITCODE -ne 0) {
            docker build -t $image (Join-Path $repo 'docker/test') 2>&1 | ForEach-Object { "$_" }
            if ($LASTEXITCODE -ne 0) { throw "test image build failed" }
        }
        New-Item -ItemType Directory -Force (Join-Path $repo 'out/api') | Out-Null
        $cmd = "/app/venv/bin/python -m pytest -c tests/team/api/pytest.ini -p no:cacheprovider --junitxml=out/api/junit.xml -rA $PytestArgs tests/team/api"
        # SQE_CASES_FILE (optional, repository-relative) runs another generated case file, e.g. the constraint demo
        docker run --rm --network sqe-weblate_default -v "${repo}:/work" -w /work `
            -e SQE_WEBLATE_URL=http://weblate:8080 -e PYTHONDONTWRITEBYTECODE=1 -e "SQE_CASES_FILE=$env:SQE_CASES_FILE" $image sh -c $cmd
        exit $LASTEXITCODE
    }
    default {
        python -I -B (Join-Path $repo 'scripts/sqe_fixture.py') $Command
        exit $LASTEXITCODE
    }
}
