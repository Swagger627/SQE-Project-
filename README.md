# Software Quality Engineering and Automated Testing of Weblate: Translation and Review

SE3002 Software Quality Engineering, Final Project, Fall 2026. Group of three students.

## System under test

| | |
|---|---|
| Application | [Weblate](https://github.com/WeblateOrg/weblate), an open-source, web-based translation management system (Python/Django, GPL-3.0) |
| Planned baseline | Release `weblate-2026.11.2`, commit `3562388dd005298e3d2c06562987dd3e07be1c89` (imported in a later phase) |
| Module | Translation and Review |
| W1: Translate | A translator saves a translation for an untranslated string; it becomes *Translated* |
| W2: Review | A reviewer approves or sends back that translation; an approved string can then be changed only by reviewers |
| Shared record | The translation unit (its text and state). W1 writes it; W2 reads and changes it. |
| Roles | Translator, Reviewer |

## Team areas

| Area | Owner |
|---|---|
| Static analysis, white-box testing, mutation, CI | Student 1 (Faseeh) |
| API testing and test-data generation | Student 2 (Mughees Hiader) |
| Use cases, usability, accessibility, security, performance | Student 3 |
| Test management | Shared |

## Status

The project was restarted on Weblate. An earlier attempt on InvenTree was retired; its commits remain in
the Git history, and the cleanup is recorded in [evidence/phase01a/](evidence/phase01a/). Installation,
test data, tests and documentation follow in the next phases.

The assignment brief is `SQE_Final_Project Fall 2026.pdf`.
