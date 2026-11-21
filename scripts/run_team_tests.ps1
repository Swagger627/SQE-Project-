<#
.SYNOPSIS
  Run our own tests (tests/team) with statement + branch coverage inside the test container.

.DESCRIPTION
  Uses the image built from docker/test/Dockerfile (sqe-inventree-test:1.7.3). The repository is
  mounted at /work; pytest-django creates an isolated SQLite test database inside the container,
  so the running InvenTree stack and its demo data are never touched.
  Output (coverage data, JSON and HTML report) goes to out/coverage/, which Git ignores.

.PARAMETER Fast
  Pass --nomigrations to pytest-django (seconds instead of about 90 s to create the test database).
  Use the default (full migrations) for evidence runs.

.EXAMPLE
  docker build -t sqe-inventree-test:1.7.3 docker/test
  ./scripts/run_team_tests.ps1
  ./scripts/run_team_tests.ps1 -Fast
#>
param([switch]$Fast)

$ErrorActionPreference = 'Stop'
$repo = Split-Path -Parent $PSScriptRoot
New-Item -ItemType Directory -Force (Join-Path $repo 'out/coverage') | Out-Null

$pytestArgs = if ($Fast) { '--nomigrations' } else { '' }
$cmd = "coverage run --rcfile=.coveragerc -m pytest $pytestArgs; rc=`$?; " +
       "coverage report --rcfile=.coveragerc; " +
       "coverage json --rcfile=.coveragerc -q -o ../../out/coverage/coverage.json; " +
       "coverage html --rcfile=.coveragerc -q -d ../../out/coverage/html; exit `$rc"

docker run --rm -v "${repo}:/work" -w /work/tests/team sqe-inventree-test:1.7.3 sh -c $cmd
exit $LASTEXITCODE
