<#
Phase 07 report evidence from GitHub (read-only; PowerShell 5.1).

  ./scripts/ci/ci_evidence.ps1 protection                     branch protection of main and the merge state of PR #1 and #10
  ./scripts/ci/ci_evidence.ps1 log -Path <job .log.gz> -Pattern <regex> [-Title <text>]
                                                              lines of a saved CI job log (evidence/phase07/ci/<run>/logs/),
                                                              downloaded unchanged from the GitHub API; the timestamp column
                                                              is shown as hh:mm:ss UTC

GitHub hides job logs from signed-out visitors, so the report shows the downloaded logs in a terminal instead.
#>
param(
    [Parameter(Mandatory)][ValidateSet('protection', 'log')][string]$Command,
    [string]$Path, [string]$Pattern = '.', [string]$Title = ''
)
$ErrorActionPreference = 'Stop'
$repo = 'Swagger627/SQE-Project-'
switch ($Command) {
    'protection' {
        $p = gh api "repos/$repo/branches/main/protection" | ConvertFrom-Json
        "Branch protection of main (GET /repos/$repo/branches/main/protection):"
        "  required status checks : $(($p.required_status_checks.checks | ForEach-Object { $_.context }) -join ', ')"
        "  applies to admins      : $($p.enforce_admins.enabled)"
        "  force pushes allowed   : $($p.allow_force_pushes.enabled)"
        "  deletion allowed       : $($p.allow_deletions.enabled)"
        ''
        foreach ($n in 1, 10) {
            $pr = gh pr view $n --repo $repo --json number,title,headRefName,state,mergeStateStatus,url | ConvertFrom-Json
            "PR #$($pr.number) [$($pr.headRefName)] $($pr.title)"
            "  $($pr.url)   state: $($pr.state)   merge state: $($pr.mergeStateStatus)"
            gh pr checks $n --repo $repo | ForEach-Object { $c = $_ -split "`t"; if ($c[0] -match 'All quality gates|Mutation gate|White-box|SonarQube|Patched|Integrity|API, browser') { '    {0,-5} {1}' -f $c[1], $c[0] } }
            ''
        }
    }
    'log' {
        $full = (Resolve-Path $Path).Path
        "Saved log: $Path$(if ($Title) { "  ($Title)" })"
        $in = [IO.Compression.GZipStream]::new([IO.File]::OpenRead($full), [IO.Compression.CompressionMode]::Decompress)
        $reader = [IO.StreamReader]::new($in, [Text.Encoding]::UTF8)
        while (($line = $reader.ReadLine()) -ne $null) {
            if ($line -match '^\uFEFF?\d{4}-\d\d-\d\dT(\d\d:\d\d:\d\d)\.\d+Z (.*)$') {
                $time, $text = $Matches[1], $Matches[2]
                if ($text -match $Pattern) { "$time  $text" }
            }
        }
        $reader.Close()
    }
}
