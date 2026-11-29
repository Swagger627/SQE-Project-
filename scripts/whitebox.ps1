<#
Phase 04 white-box tooling (run from the repository root in PowerShell).

  ./scripts/whitebox.ps1 test [-PytestArgs '...']   white-box tests with statement + branch coverage
                                                    (JUnit, terminal, HTML and XML reports in out/whitebox/)
  ./scripts/whitebox.ps1 quick [-PytestArgs '...']  the same tests without coverage (fast feedback)
  ./scripts/whitebox.ps1 mutate [-PytestArgs validators|permissions] [-Workers N]
                                                    Cosmic Ray mutation run (tests/team/mutation/), results in out/mutation/
  ./scripts/whitebox.ps1 sonar                      SonarQube Community analysis (tests/team/sonar/), results in out/sonar/
  ./scripts/whitebox.ps1 patched                    the patched application (pinned Weblate + patches/weblate/*.patch, applied
                                                    to a copy): white-box tests with SQE_APPLICATION=patched and Weblate's
                                                    own tests of the patched code (tests/team/whitebox/run_patched.sh)
  ./scripts/whitebox.ps1 down                       stop the disposable test database (and SonarQube if running)

Isolation: the tests use a throwaway PostgreSQL container (sqe-unit-db, data in tmpfs) on its own internal network
(sqe-unit). They never connect to the sqe-weblate stack or its fixture. The repository is mounted read-only, so
neither upstream/ nor the tests can be changed by a run; only out/ is writable. Weblate's test data goes to
CI_BASE_DIR=/tmp/sqe-unit inside the container (settings_test.py L53-56).
#>
param(
    [Parameter(Mandatory)][ValidateSet('test', 'quick', 'mutate', 'sonar', 'patched', 'down')][string]$Command,
    [string]$PytestArgs = '',
    [int]$Workers = 0
)
$ErrorActionPreference = 'Continue'
$repo = (Resolve-Path "$PSScriptRoot/..").Path
$image = 'sqe-weblate-test:2026.11.2'
$postgres = 'postgres:18-alpine@sha256:0115267ab5a509022df9319c77be365cef335adb71556c75f60f5360ee247e71'

function Start-TestDb {
    docker network inspect sqe-unit *> $null
    if ($LASTEXITCODE -ne 0) { docker network create --internal sqe-unit | Out-Null }
    $running = docker ps -q --filter name=^sqe-unit-db$
    if (-not $running) {
        docker rm -f sqe-unit-db *> $null
        # trust auth is safe here: the network is internal and the database holds only generated test data
        docker run -d --name sqe-unit-db --network sqe-unit --tmpfs /var/lib/postgresql:rw `
            -e POSTGRES_USER=weblate -e POSTGRES_DB=weblate -e POSTGRES_HOST_AUTH_METHOD=trust $postgres | Out-Null
    }
    for ($i = 0; $i -lt 60; $i++) {
        docker exec sqe-unit-db pg_isready -U weblate -h 127.0.0.1 *> $null
        if ($LASTEXITCODE -eq 0) { return }
        Start-Sleep -Seconds 1
    }
    throw 'test database did not start'
}

function Invoke-TestContainer([string]$Cmd, [string[]]$Extra = @()) {
    docker image inspect $image *> $null
    if ($LASTEXITCODE -ne 0) {
        docker build -t $image (Join-Path $repo 'docker/test') 2>&1 | ForEach-Object { "$_" }
        if ($LASTEXITCODE -ne 0) { throw 'test image build failed' }
    }
    Start-TestDb
    $dockerArgs = @('run', '--rm', '--network', 'sqe-unit', '-v', "${repo}:/work:ro", '-v', "${repo}/out:/work/out", '-w', '/work',
        '-e', 'CI_DB_HOST=sqe-unit-db', '-e', 'CI_DB_USER=weblate', '-e', 'CI_DB_NAME=weblate',
        '-e', 'CI_BASE_DIR=/tmp/sqe-unit', '-e', 'DJANGO_SETTINGS_MODULE=weblate.settings_test',
        '-e', 'PYTHONPATH=/work/upstream/weblate', '-e', 'PYTHONDONTWRITEBYTECODE=1', '-e', 'COVERAGE_FILE=/work/out/whitebox/.coverage') + $Extra + @($image, 'sh', '-c', $Cmd)
    docker @dockerArgs
}

New-Item -ItemType Directory -Force (Join-Path $repo 'out/whitebox'), (Join-Path $repo 'out/mutation'), (Join-Path $repo 'out/sonar'), (Join-Path $repo 'out/patched') | Out-Null
switch ($Command) {
    'test' {
        # The 9 modules that hold the inventoried functions: terminal and HTML reports. JSON and XML cover the whole
        # Weblate package (overall figure); function_coverage.py derives the per-function and selected-scope figures.
        $modules = '*/auth/permissions.py,*/trans/validators.py,*/trans/models/unit.py,*/trans/models/translation.py,*/trans/forms.py,*/api/views.py,*/api/serializers.py,*/checks/chars.py,*/trans/views/edit.py'
        $cov = '/app/venv/bin/python -m coverage'
        $rc = '--rcfile=tests/team/whitebox/coveragerc'
        $cmd = '/app/venv/bin/python -m pytest -c tests/team/whitebox/pytest.ini -p no:cacheprovider -rA ' +
            '--junitxml=out/whitebox/junit.xml --cov --cov-config=tests/team/whitebox/coveragerc --cov-branch --cov-report= ' +
            "$PytestArgs tests/team/whitebox; status=`$?; " +
            "$cov report -m $rc --include='$modules'; $cov html $rc --include='$modules' -d out/whitebox/html --quiet; " +
            "$cov xml $rc -o out/whitebox/coverage.xml --quiet; $cov json $rc -o out/whitebox/coverage.json --quiet; " +
            '/app/venv/bin/python tests/team/whitebox/function_coverage.py out/whitebox/coverage.json out/whitebox/function_coverage.md; exit $status'
        Invoke-TestContainer $cmd
        exit $LASTEXITCODE
    }
    'quick' {
        Invoke-TestContainer "/app/venv/bin/python -m pytest -c tests/team/whitebox/pytest.ini -p no:cacheprovider -q $PytestArgs tests/team/whitebox"
        exit $LASTEXITCODE
    }
    'mutate' {
        # -PytestArgs selects the sessions ('validators', 'permissions' or both, the default). A separate test
        # database name keeps mutation runs independent of the 'test' command's database.
        $sessions = if ($PytestArgs) { $PytestArgs } else { 'validators permissions' }
        if ($Workers -le 0) {
            Invoke-TestContainer 'sh tests/team/mutation/run_mutation.sh' @('-e', "CI_DB_NAME=weblate_mut_$($sessions -replace ' ', '_')", '-e', "SQE_MUT_SESSIONS=$sessions")
            exit $LASTEXITCODE
        }
        # -Workers N (one session): Cosmic Ray's HTTP distributor runs mutants on N worker containers in parallel.
        # Each worker has its own copy of the source (/tmp/mut) and its own test database.
        Start-TestDb
        $urls = @()
        foreach ($n in 1..$Workers) {
            $name = "sqe-mut-w$n"
            docker rm -f -v $name *> $null
            docker run -d --name $name --network sqe-unit -v "${repo}:/work:ro" -v "${repo}/out:/work/out" -w /work `
                -e CI_DB_HOST=sqe-unit-db -e CI_DB_USER=weblate -e "CI_DB_NAME=weblate_mut_w$n" -e CI_BASE_DIR=/tmp/sqe-unit `
                -e DJANGO_SETTINGS_MODULE=weblate.settings_test -e PYTHONDONTWRITEBYTECODE=1 $image sh tests/team/mutation/worker.sh | Out-Null
            $urls += "'http://${name}:9876'"
        }
        Start-Sleep -Seconds 20  # workers copy the source and start listening
        # $env:SQE_MUT_SURVIVORS_OF (e.g. 'permissions.sqlite') re-runs only that session's survivors; $env:SQE_MUT_SUFFIX names the results
        Invoke-TestContainer 'sh tests/team/mutation/run_parallel.sh' @('-e', "SQE_MUT_SESSIONS=$sessions", '-e', "SQE_WORKER_URLS=$($urls -join ', ')",
            '-e', "SQE_MUT_SURVIVORS_OF=$env:SQE_MUT_SURVIVORS_OF", '-e', "SQE_MUT_SUFFIX=$env:SQE_MUT_SUFFIX")
        $status = $LASTEXITCODE
        foreach ($n in 1..$Workers) { docker rm -f -v "sqe-mut-w$n" *> $null }  # -v: also the image's anonymous volumes
        exit $status
    }
    'sonar' {
        & (Join-Path $repo 'tests/team/sonar/run_sonar.ps1')
        exit $LASTEXITCODE
    }
    'patched' {
        Invoke-TestContainer 'sh tests/team/whitebox/run_patched.sh' @('-e', 'CI_DB_NAME=weblate_patched', '-e', 'PYTHONPATH=/tmp/app')
        exit $LASTEXITCODE
    }
    'down' {
        docker rm -f -v sqe-unit-db sqe-sonarqube *> $null
        "stopped the test database and SonarQube (if they were running)"
    }
}
