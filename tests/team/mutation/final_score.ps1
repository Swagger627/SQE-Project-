<#
Final mutation score of Phase 04, computed from the saved Cosmic Ray summaries (no new mutation run).

  ./tests/team/mutation/final_score.ps1

Run 1 executed every mutant; run 3 re-ran only the 22 run-1 survivors against the final tests. The four survivors
of run 3 are the equivalent mutants S03, S10, S14 and S17 (docs/white-box-testing.md section 7.4).
#>
$dir = Join-Path $PSScriptRoot '../../../evidence/phase04/mutation'
function Get-Total($file) {
    $line = (Select-String -Path (Join-Path $dir $file) -Pattern '^Executed (\d+), killed (\d+), survived (\d+)').Matches[0]
    [pscustomobject]@{ Executed = [int]$line.Groups[1].Value; Killed = [int]$line.Groups[2].Value; Survived = [int]$line.Groups[3].Value }
}
$run1 = Get-Total 'mutation_run1_summary.md'
$run3 = Get-Total 'mutation_run3_summary.md'
$equivalent = 4

Write-Host "Run 1 (all mutants)                : executed $($run1.Executed), killed $($run1.Killed), survived $($run1.Survived)  -> $('{0:N1}' -f (100 * $run1.Killed / $run1.Executed))%"
Write-Host "Run 3 (the run-1 survivors, final) : executed $($run3.Executed), killed $($run3.Killed), survived $($run3.Survived)"
Write-Host ''
Write-Host 'Run-3 survivors (all four classified as equivalent):'
Select-String -Path (Join-Path $dir 'mutation_run3_summary.md') -Pattern '^### S0' | ForEach-Object { '  ' + $_.Line.Substring(4) }
Write-Host ''
$killed = $run1.Killed + $run3.Killed
Write-Host "Killed in total                    : $($run1.Killed) + $($run3.Killed) = $killed of $($run1.Executed)"
Write-Host ("Mutation score (all executed)      : {0} / {1} = {2:N1}%" -f $killed, $run1.Executed, (100 * $killed / $run1.Executed))
Write-Host ("Mutation score (equivalents excl.) : {0} / ({1} - {2}) = {3:N1}%" -f $killed, $run1.Executed, $equivalent, (100 * $killed / ($run1.Executed - $equivalent)))
