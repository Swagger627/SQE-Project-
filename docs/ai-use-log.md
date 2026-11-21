# AI-use record

Required by the assignment (section 7): tool, purpose, output, and what we checked or changed.
The full prompts are kept by the team.

| Date | Phase / owner | Tool | Purpose (prompt summary) | AI output | What the student verified or changed |
|---|---|---|---|---|---|
| 2026-11-21 | 01 / all | Claude Code (Claude Opus 5.5) | Research and score 5 candidate open-source MIS repositories against the brief | Comparison and recommendation of InvenTree Build Orders | Team reviewed the candidates and the evidence links, and chose InvenTree |
| 2026-11-21 | 02A–02B / Student 1 | Claude Code | Git setup; local feasibility run of InvenTree 1.7.3 through its API | `.gitignore`; local stack; W1/W2 API walkthrough; possible race defect observed | Student reviewed the walkthrough results and approved each step |
| 2026-11-21 | 03 / Student 1 | Claude Code | Source-management options, unit/mutation feasibility, concurrency analysis | Feasibility report (no code) | Student approved the selective-import approach |
| 2026-11-21 | 04A / Student 1 | Claude Code | Import the pinned upstream backend; baseline docs; verification script | `upstream/` import, `BASELINE.md`, `UPSTREAM_MANIFEST.txt`, `scripts/verify_upstream.py`, `README.md` (commit b78f7d2, co-authored trailer) | Verify script PASS (online check included); tampering self-test; author confirmed before commit |
| 2026-11-21 | 04B / Student 1 | Claude Code | Fix worker health; minimal test container; one source-level test with branch coverage; small Cosmic Ray experiment | Worker cause diagnosis and restart; `docker/test/Dockerfile`; `tests/team/` config and one test module; `scripts/run_team_tests.ps1`; `docs/environment.md`; evidence in `evidence/phase04b/` | All results are real command output (see the evidence README). Student to review before commit: test assertions, coverage figures, mutant outcomes |
| 2026-11-21 | 04C / Student 1 | Claude Code | Review and commit the Phase 04B work | Cross-check of documented figures against saved evidence; corrected one unsupported claim (exit code missing from `07`); re-ran build and `-Fast` tests (`10`); recorded `pip freeze` (`11`); secret scan | Student approved the commit of the reviewed files |
