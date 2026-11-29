# CI mutation gate

| Session | Shards | Mutants executed | Killed | Incompetent | Survived | of which reviewed equivalent | Unexpected survivors |
|---|---|---|---|---|---|---|---|
| validators (`trans/validators.py`) | 4 | 91 | 90 | 0 | 1 | 1 | none |
| permissions (`auth/permissions.py`) | 8 | 184 | 181 | 0 | 3 | 3 | none |

Mutation score over all executed mutants: 271/275 = **98.5%**  
Mutation score without the 4 reviewed equivalent mutants: 271/271 = **100.0%** (gate: 100%)  
Executed mutants: 275 (gate: 275)

## Result

- PASS: every executed mutant was killed except the reviewed equivalent mutants
