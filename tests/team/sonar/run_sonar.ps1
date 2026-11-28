<#
SonarQube Community analysis of the W1/W2 modules (called by ./scripts/whitebox.ps1 sonar).

1. Starts SonarQube Community (pinned image, container sqe-sonarqube, network sqe-sonar, port 127.0.0.1:9000).
   SONAR_ES_BOOTSTRAP_CHECKS_DISABLE=true avoids a WSL kernel setting; no global Docker or WSL change.
2. On a fresh server, replaces the default admin password with a random one kept in the git-ignored
   local/sonar.env (never printed). A token is generated for this run and revoked at the end.
3. Project "sqe-weblate": the default Python profile ("Sonar way core" in 26.10) and the default quality gate
   ("Sonar way"), both unchanged.
   Sources: the 9 pinned Weblate modules that hold the W1/W2 functions; tests: tests/team; coverage:
   out/whitebox/coverage.xml (run ./scripts/whitebox.ps1 test first).
4. Project "sqe-weblate-complexity": the same application sources with a copy of the default profile in which only the rule
   python:FunctionComplexity has maximumFunctionComplexityThreshold 0, so Sonar reports the cyclomatic complexity of every function
   (used only to compare with the hand-calculated CFG). Its issues are not counted as findings.
5. Exports measures, issues, hotspots and the gate status to out/sonar/ (tests/team/sonar/sonar_report.py).
#>
$ErrorActionPreference = 'Continue'
$repo = (Resolve-Path "$PSScriptRoot/../../..").Path
$server = 'sonarqube:26.10.0.133078-community@sha256:f95aaa9016dd4e92c7d70691167a6d96dbb5d8acffd61eba1cb4335d364a7840'
$scanner = 'sonarsource/sonar-scanner-cli:12.4.0.4321_8.4.0@sha256:6e6eca4d552695a98fb7dab84f0c1bd0885ebbfe272654d1552e24bd7f452d51'
$base = 'http://127.0.0.1:9000'
$envFile = Join-Path $repo 'local/sonar.env'
$modules = @('auth/permissions.py', 'trans/validators.py', 'trans/models/unit.py', 'trans/models/translation.py', 'trans/forms.py',
    'api/views.py', 'api/serializers.py', 'checks/chars.py', 'trans/views/edit.py') | ForEach-Object { "upstream/weblate/weblate/$_" }
New-Item -ItemType Directory -Force (Join-Path $repo 'out/sonar') | Out-Null

function Invoke-Sonar($Method, $Path, $Body, $User, $Pass) {
    $pair = [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes("${User}:${Pass}"))
    # -ErrorAction Stop: a failed API call stops the run (the finally block still revokes the token)
    Invoke-RestMethod -Method $Method -Uri "$base$Path" -Headers @{ Authorization = "Basic $pair" } -Body $Body -TimeoutSec 120 -ErrorAction Stop
}

# 1. server
docker network inspect sqe-sonar *> $null
if ($LASTEXITCODE -ne 0) { docker network create sqe-sonar | Out-Null }
if (-not (docker ps -q --filter name=^sqe-sonarqube$)) {
    docker rm -f -v sqe-sonarqube *> $null
    docker run -d --name sqe-sonarqube --network sqe-sonar -p 127.0.0.1:9000:9000 --memory 3g `
        -e SONAR_ES_BOOTSTRAP_CHECKS_DISABLE=true $server | Out-Null
    if (Test-Path $envFile) { Remove-Item $envFile }  # a new server has the default password again
}
$up = $false
for ($i = 0; $i -lt 120 -and -not $up; $i++) {
    try { $up = (Invoke-RestMethod "$base/api/system/status" -TimeoutSec 5).status -eq 'UP' } catch { }
    if (-not $up) { Start-Sleep -Seconds 5 }
}
if (-not $up) { throw 'SonarQube did not start' }
"SonarQube is up: $((Invoke-RestMethod "$base/api/server/version"))"

# 2. credentials (never printed)
if (-not (Test-Path $envFile)) {
    $chars = (48..57) + (65..90) + (97..122)
    $pass = (-join ($chars | Get-Random -Count 24 | ForEach-Object { [char]$_ })) + '#a1A'
    Invoke-Sonar POST '/api/users/change_password' @{ login = 'admin'; previousPassword = 'admin'; password = $pass } 'admin' 'admin' | Out-Null
    Set-Content -Path $envFile -Value "SONAR_ADMIN_PASSWORD=$pass" -Encoding ascii
    'admin password replaced (stored in local/sonar.env)'
}
$pass = ((Get-Content $envFile) -split '=', 2)[1]
$tokenName = "sqe-run-$(Get-Date -Format yyyyMMddHHmmss)"
$token = (Invoke-Sonar POST '/api/user_tokens/generate' @{ name = $tokenName } 'admin' $pass).token
$status = 1

try {
    # 3./4. projects and the complexity-only profile
    foreach ($key in 'sqe-weblate', 'sqe-weblate-complexity') {
        if (-not (Invoke-Sonar GET "/api/projects/search?projects=$key" $null 'admin' $pass).components) {
            Invoke-Sonar POST '/api/projects/create' @{ project = $key; name = $key } 'admin' $pass | Out-Null
        }
    }
    $profiles = (Invoke-Sonar GET '/api/qualityprofiles/search?language=py' $null 'admin' $pass).profiles
    $complexity = $profiles | Where-Object { $_.name -eq 'SQE complexity only' }
    if (-not $complexity) {
        $default = ($profiles | Where-Object { $_.isDefault }).key   # 'Sonar way core' in SonarQube 26.10
        $complexity = Invoke-Sonar POST '/api/qualityprofiles/copy' @{ fromKey = $default; toName = 'SQE complexity only' } 'admin' $pass
    }
    Invoke-Sonar POST '/api/qualityprofiles/activate_rule' @{ key = $complexity.key; rule = 'python:FunctionComplexity'; params = 'maximumFunctionComplexityThreshold=0' } 'admin' $pass | Out-Null
    Invoke-Sonar POST '/api/qualityprofiles/add_project' @{ language = 'py'; project = 'sqe-weblate-complexity'; qualityProfile = 'SQE complexity only' } 'admin' $pass | Out-Null

    # Read-only dashboard access without signing in, for the report screenshots. The server is a throwaway local
    # container listening on 127.0.0.1 only; this does not change any quality profile, gate or result.
    Invoke-Sonar POST '/api/settings/set' @{ key = 'sonar.forceAuthentication'; value = 'false' } 'admin' $pass | Out-Null

    $scanEnv = Join-Path $repo 'local/sonar-scan.env'
    Set-Content -Path $scanEnv -Value "SONAR_HOST_URL=http://sqe-sonarqube:9000`nSONAR_TOKEN=$token" -Encoding ascii
    $common = @('run', '--rm', '--network', 'sqe-sonar', '--env-file', $scanEnv, '-v', "${repo}:/work:ro", '-w', '/work', $scanner,
        '-Dsonar.projectBaseDir=/work', '-Dsonar.working.directory=/tmp/scannerwork', '-Dsonar.python.version=3.14',
        '-Dsonar.scm.disabled=true', "-Dsonar.sources=$($modules -join ',')", '-Dsonar.qualitygate.wait=true',
        # third-party packages installed for the Phase 05 browser tests (git-ignored) are not project code
        '-Dsonar.exclusions=**/node_modules/**', '-Dsonar.test.exclusions=**/node_modules/**')
    "== analysis: sqe-weblate (Sonar way profile and gate; application + test code; coverage imported)"
    docker @($common + @('-Dsonar.projectKey=sqe-weblate', '-Dsonar.tests=tests/team',
        '-Dsonar.python.coverage.reportPaths=out/whitebox/coverage.xml')) 2>&1 | Select-String -Pattern 'ANALYSIS SUCCESSFUL|QUALITY GATE|EXECUTION|ERROR|WARN.*coverage|Sensor Cobertura|Parsing report' | ForEach-Object { "$_" }
    "== analysis: sqe-weblate-complexity (function complexity only)"
    docker @($common + @('-Dsonar.projectKey=sqe-weblate-complexity')) 2>&1 | Select-String -Pattern 'ANALYSIS SUCCESSFUL|EXECUTION|ERROR' | ForEach-Object { "$_" }
    Remove-Item $scanEnv

    # 5. export
    $env:SONAR_TOKEN = $token
    python -I -B (Join-Path $repo 'tests/team/sonar/sonar_report.py') (Join-Path $repo 'out/sonar')
    $status = $LASTEXITCODE
    Remove-Item Env:SONAR_TOKEN
} finally {
    Invoke-Sonar POST '/api/user_tokens/revoke' @{ name = $tokenName } 'admin' $pass | Out-Null
    'run token revoked'
}
exit $status
