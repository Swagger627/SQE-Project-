<#
Select the student who does the next piece of work: GitHub CLI account + this repository's Git author.

    ./scripts/switch-student.ps1 1    # Faseeh
    ./scripts/switch-student.ps1 2    # Mughees Hiader
    ./scripts/switch-student.ps1 3    # Mazhar

Switches the GitHub CLI account (gh auth switch), checks it with `gh api user`, sets the repository-local
user.name / user.email, and checks that Git's credential helper for github.com is the GitHub CLI (so pushes use the
selected account). Exits with code 1 if anything cannot be verified. It never commits, pushes, or stores tokens, and
never changes global Git settings.
#>
param([Parameter(Mandatory = $true)][ValidateSet('1', '2', '3')][string]$Student)

$ErrorActionPreference = 'Continue'
$Repo = 'Swagger627/SQE-Project-'

# Email = $null -> the account's GitHub no-reply address ("<id>+<login>@users.noreply.github.com").
# An explicit email must be one GitHub already links to that account (checked against the repository's commits).
$Students = @{
    '1' = @{ Name = 'Faseeh';         Login = 'Swagger627';       Email = 'faseehahmed39@gmail.com' }
    '2' = @{ Name = 'Mughees Hiader'; Login = 'MugheesHiader476'; Email = $null }
    '3' = @{ Name = 'Mazhar';         Login = $null;              Email = $null }   # set Login after his first `gh auth login`
}

function Stop-Switch($Message) {
    Write-Host "NOT SWITCHED: $Message" -ForegroundColor Red
    exit 1
}

$s = $Students[$Student]
if (-not $s.Login) {
    Stop-Switch "Student $Student ($($s.Name)) has no connected GitHub account yet. He signs in with: gh auth login --hostname github.com --git-protocol https --web   (then add his login to this script)"
}

# 1-3. switch the GitHub CLI account and verify it
gh auth switch --hostname github.com --user $s.Login *> $null
if ($LASTEXITCODE -ne 0) { Stop-Switch "$($s.Login) is not signed in to the GitHub CLI (gh auth status lists the accounts)." }
$me = gh api user | ConvertFrom-Json
if ($LASTEXITCODE -ne 0 -or $me.login -ne $s.Login) { Stop-Switch "active GitHub account is '$($me.login)', expected '$($s.Login)'." }

# 4. commit email linked to this account
$noreply = "$($me.id)+$($me.login)@users.noreply.github.com"
if ($s.Email) {
    $linked = gh api "repos/$Repo/commits?author=$($s.Login)&per_page=50" | ConvertFrom-Json
    if ($LASTEXITCODE -ne 0 -or -not ($linked | Where-Object { $_.commit.author.email -eq $s.Email })) {
        Stop-Switch "cannot confirm that GitHub links $($s.Email) to $($s.Login)."
    }
    $email = $s.Email
} else {
    $email = $noreply
}

# 5. repository-local Git author (global settings untouched)
git config --local user.name $s.Name
git config --local user.email $email
if ((git config --local user.name) -ne $s.Name -or (git config --local user.email) -ne $email) { Stop-Switch 'could not set the repository-local Git author.' }

# 6. credential helper: git must ask the GitHub CLI (which serves the active account) for github.com
$helper = git config --get-urlmatch credential.helper https://github.com
$helperOk = $helper -match 'gh(\.exe)?.?\s+auth git-credential'
$access = gh api "repos/$Repo" 2>$null | ConvertFrom-Json
$readable = $LASTEXITCODE -eq 0
$push = $readable -and $access.permissions.push

Write-Host "Student        : $Student"
Write-Host "Student name   : $($s.Name)"
Write-Host "GitHub account : $($me.login) (verified with gh api user)"
Write-Host "Git author     : $($s.Name) <$email>"
Write-Host ("Git push auth  : " + $(if ($helperOk) { "GitHub CLI credential helper -> $($me.login)" } else { "NOT GUARANTEED: github.com helper is '$helper', not the GitHub CLI" }))
Write-Host ("Repo access    : " + $(if ($push) { "write access to $Repo" } elseif ($readable) { "read-only access to $Repo" } else { "NO ACCESS to $Repo (needs a collaborator invitation)" }))
if (-not $helperOk) { exit 1 }
exit 0
