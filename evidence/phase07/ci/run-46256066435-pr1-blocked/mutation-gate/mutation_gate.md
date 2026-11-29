# CI mutation gate

| Session | Shards | Mutants executed | Killed | Incompetent | Survived | of which reviewed equivalent | Unexpected survivors |
|---|---|---|---|---|---|---|---|
| validators (`trans/validators.py`) | 4 | 91 | 90 | 0 | 1 | 1 | none |
| permissions (`auth/permissions.py`) | 8 | 184 | 180 | 0 | 4 | 3 | L757 core/NumberReplacer |

Mutation score over all executed mutants: 270/275 = **98.2%**  
Mutation score without the 4 reviewed equivalent mutants: 270/271 = **99.6%** (gate: 100%)  
Executed mutants: 275 (gate: 275)

## Result

- FAIL: permissions: killable survivor core/NumberReplacer occurrence 2 at auth/permissions.py L757 col 48 (not a reviewed equivalent mutant)
