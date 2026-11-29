# Project patches to the pinned Weblate release

`upstream/weblate/` stays byte-identical to Weblate 2026.11.2 (commit `3562388d`; `scripts/verify_upstream.py`).
A defect the team decides to fix is fixed by a reviewed patch file in this folder, never in `upstream/`.

The **patched application** is the pinned release plus every `*.patch` here, applied in file-name order to a copy
of the source inside the test container (`tests/team/whitebox/run_patched.sh`):

    ./scripts/whitebox.ps1 patched      # laptop
    bash scripts/ci/ci.sh patched       # CI job "Patched application"

It runs all white-box tests with `SQE_APPLICATION=patched` (tests of a fixed defect then expect the fixed behaviour)
and Weblate's own tests of the patched code. Every other CI gate (coverage, mutation, SonarQube, integration)
measures the pinned release, so the Phase 03-06 results stay comparable.

Rules for a patch: one defect per file, named `NNNN-<defect id>-<summary>.patch`; a header explaining the defect, the
fix and the regression tests; the smallest change that fixes the defect; the same number of lines as the original
file where possible, so the function inventory, coverage scope and mutation line filters stay valid.
