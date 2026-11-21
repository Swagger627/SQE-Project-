# AI-use record

Required by the assignment (section 7): tool, purpose, output, and what we checked or changed.
The full prompts are kept by the team.

Two AI tools are used:
- **ChatGPT (OpenAI):** project planner, prompt engineer and reviewer. It writes the phase prompts
  (01 to 05C) that are given to Claude Code, and reviews Claude Code's reports between phases, for
  example asking in 05C for the requirements-coverage metric to be corrected.
- **Claude Code (Claude Opus 5.5):** carries out the investigation, documentation and verification
  in the repository.

The students decide and approve every step, and review all outputs before committing.

| Date | Phase / owner | Tool | Purpose (prompt summary) | AI output | What the student verified or changed |
|---|---|---|---|---|---|
| 2026-11-21 | 01 to 05C / all | ChatGPT | Planning the phases; writing each phase prompt; reviewing Claude Code's phase reports | Phase prompts 01 to 05C; review feedback (for example 05C: coverage metric, PRELIMINARY labels, provisional schedule) | **To be completed by the team:** which ChatGPT suggestions were accepted, changed or rejected |

| Date | Phase / owner | Tool | Purpose (prompt summary) | AI output | What the student verified or changed |
|---|---|---|---|---|---|
| 2026-11-21 | 01 / all | Claude Code (Claude Opus 5.5) | Research and score 5 candidate open-source MIS repositories against the brief | Comparison and recommendation of InvenTree Build Orders | Team reviewed the candidates and the evidence links, and chose InvenTree |
| 2026-11-21 | 02A–02B / Student 1 | Claude Code | Git setup; local feasibility run of InvenTree 1.7.3 through its API | `.gitignore`; local stack; W1/W2 API walkthrough; possible race defect observed | Student reviewed the walkthrough results and approved each step |
| 2026-11-21 | 03 / Student 1 | Claude Code | Source-management options, unit/mutation feasibility, concurrency analysis | Feasibility report (no code) | Student approved the selective-import approach |
| 2026-11-21 | 04A / Student 1 | Claude Code | Import the pinned upstream backend; baseline docs; verification script | `upstream/` import, `BASELINE.md`, `UPSTREAM_MANIFEST.txt`, `scripts/verify_upstream.py`, `README.md` (commit b78f7d2, co-authored trailer) | Verify script PASS (online check included); tampering self-test; author confirmed before commit |
| 2026-11-21 | 04B / Student 1 | Claude Code | Fix worker health; minimal test container; one source-level test with branch coverage; small Cosmic Ray experiment | Worker cause diagnosis and restart; `docker/test/Dockerfile`; `tests/team/` config and one test module; `scripts/run_team_tests.ps1`; `docs/environment.md`; evidence in `evidence/phase04b/` | All results are real command output (see the evidence README). Student to review before commit: test assertions, coverage figures, mutant outcomes |
| 2026-11-21 | 04C / Student 1 | Claude Code | Review and commit the Phase 04B work | Cross-check of documented figures against saved evidence; corrected one unsupported claim (exit code missing from `07`); re-ran build and `-Fast` tests (`10`); recorded `pip freeze` (`11`); secret scan | Student approved the commit of the reviewed files |
| 2026-11-21 | 05A / shared (coordinated by Student 1) | Claude Code | Requirements, business rules, test basis and initial traceability for W1/W2 from the pinned source and docs | `docs/requirements.md`, `docs/business-rules.md`, `docs/test-basis.md`, `docs/traceability.md` (inventory generated from the source by script); README update | Every cited line was spot-checked against the pinned source, and ranges were corrected to exact function bounds. Behaviour not backed by committed evidence is labelled (02B session record). Team to review the FR wording, the BR-02 choice (CD-01) and the assumptions A-01 to A-06 |
| 2026-11-21 | 05B / shared (coordinated by Student 1) | Claude Code | Test plan, risk register, three-point estimates, release criteria, GQM progress log; traceability update | `docs/test-plan.md`, `docs/risk-register.md`, `docs/estimation.md`, `docs/release-criteria.md`, `docs/progress-log.md`; traceability matrix extended with risks, techniques and levels; README. **Correction to 05A:** `requirements.md` said the roles were created by "our setup script", but they were made by an uncommitted scratch helper, so it was reworded. | Risk scores, levels and PERT figures computed by script, not by hand. No actual efforts or results invented (NOT RECORDED or PENDING). Team to review: likelihood and impact justifications, RC-03 thresholds, schedule (submission date unknown), workload split |
| 2026-11-21 | 05C / shared (coordinated by Student 1) | Claude Code | Final audit of the 05A/05B documents and local commit | **Corrections (41 exact-match edits in 8 files):** (1) GQM-01 redefined to count only FULLY VERIFIED FRs; statuses NOT TESTED, PARTIALLY TESTED and FULLY VERIFIED introduced; FR-03 reclassified as PARTIALLY TESTED; coverage corrected from 1/12 to **0/12** (the two passing feasibility tests are kept in the history). (2) All Phase 02B observations labelled **PRELIMINARY**, with a list of the five items still needing formal tests. (3) Schedule marked **PROVISIONAL**. (4) RC-01(a) uses FULLY VERIFIED coverage. No thresholds were lowered. | Automated consistency check run (results saved in `evidence/phase05/audit-05c.txt`): counts, 5×5 scores, PERT and owner sums recalculated, IDs, links, release criteria, test plan sections. **Still requires human verification:** the FR wording and risk ratings, the RC-03 thresholds, the effort split, and the ChatGPT row above |
