# Introduction and scope

## 1. System under test and why it was chosen

| Item | Value |
|---|---|
| Application | Weblate, an open-source, web-based translation management system (Python 3.14, Django 6.0, GPL-3.0) |
| Upstream | https://github.com/WeblateOrg/weblate |
| Pinned baseline | release `weblate-2026.11.2`, commit `3562388dd005298e3d2c06562987dd3e07be1c89`, imported unchanged in `upstream/weblate/` (2,693 files, verified on every CI run) |
| Running version | Docker image `weblate/weblate:2026.11.2.0` (digest-pinned), whose code is identical to the baseline |
| Module | Translation and Review |
| Workflows | **W1** Translate: a translator saves a translation for an untranslated string. **W2** Review: a reviewer approves the translation or sends it back for editing |
| Shared record | the translation unit (its text and state): W1 writes it, W2 reads and changes it, and W1 must respect W2's decision |
| Roles | Translator (team *Translate*), Reviewer (team *Review*); a signed-in non-member and an anonymous visitor are used as negative roles |

Weblate is a management information system for translation work: it records projects, components, translation
units, users, teams and permissions, keeps a change history, enforces a review workflow and reports statistics. It
meets every selection condition of the brief: a usable browser interface, an HTTP REST API for both workflows,
persistent storage (PostgreSQL plus a Git repository of PO files), and server-side source code that can be tested in
isolation. The project was restarted on Weblate after an earlier attempt on another system was retired (its commits
remain in the history), so that no other group in the registration sheet used the same repository.

![System and test architecture](../diagrams/architecture.png)

*Figure 1.1. Architecture of the system under test and of the test environment (drawn for this report from the
Compose file and the test scripts). Weblate runs as one container (nginx, the Django application and Celery
workers) with PostgreSQL and Valkey; black-box tests reach it over HTTP, while white-box tests import the pinned
source in an isolated container with a throwaway database. GitHub Actions runs the same images and scripts.*

## 2. Objectives

1. Define testable requirements (12 FRs, 4 NFRs) and four business rules for W1 and W2 from Weblate's documentation
   and source, with a documented test basis.
2. Plan the testing with a risk register, three-point estimates, measurable release criteria and traceability.
3. Test the API with equivalence partitioning and three-point boundary-value analysis, driven by a generator that
   reads a focused OpenAPI specification.
4. Reach 100% statement and branch coverage of the server-side business logic of both workflows, with MCC and
   MC/DC on the critical permission module, SonarQube metrics and mutation analysis with custom operators.
5. Specify six use cases and automate every flow in Playwright; evaluate usability and accessibility before and
   after a fix.
6. Assess defensive security, performance and recovery against limits set before testing.
7. Enforce all of the above in a CI pipeline that blocks a bad pull request, fix a real defect through a pull
   request, manage the defects, and give an evidence-based release decision.

## 3. Scope and exclusions

In scope: W1 and W2 through the REST API (`PATCH /api/units/{id}/`, unit and translation reads) and the web editor;
the 22 server-side functions that implement their rules (Chapter 4); the roles above; the shared translation unit
and its persistence in the database and the PO file.

Out of scope: other Weblate modules (glossary, machine translation, add-ons except where DC-02 required it,
billing, VCS integrations), suggestion voting as a workflow, multi-server deployment, HTTPS (the test stack is
HTTP-only on 127.0.0.1), real user data (only synthetic accounts and strings), and Weblate's own test suite, which
earns no marks (it is used only as a regression check of the DC-02 patch).

## 4. Why W1 and W2 are representative

W1 is the write path of the module and W2 its control path. Together they exercise every business rule: the length
limit (BR-01) on every save, the two-condition approval decision (BR-02) in W2, the state-change protection of
approved strings (BR-03) when W1 runs after W2, and the text/state consistency rule (BR-04) on every write. They
involve two roles with different permissions and one shared record, so cross-workflow checks (a translator's save
after a reviewer's decision, stale editors, FR-12) are possible.

![W1 workflow](../diagrams/w1.png)

*Figure 1.2. W1 (translate): the server-side checks a save passes and the resulting state (drawn for this report
from business-rules.md and the function inventory).*

![W2 workflow](../diagrams/w2.png)

*Figure 1.3. W2 (review): approval and send-back, the BR-02 decision and the effect on later W1 edits (BR-03).*

## 5. Team, ownership and constraints

| Student | Roll number | GitHub | Owned area (brief, section 6) | Use cases |
|---|---|---|---|---|
| Faseeh | 24I-3009 | Swagger627 | (1) static analysis, white-box testing, mutation, CI | UC-01, UC-02 |
| Mughees Hiader | 24I-3181 | MugheesHiader476 | (2) API testing and automated test-data generation | UC-03, UC-04 |
| Mazhar | 24I-3077 | mazhar3077 | (3) use cases, usability, accessibility, security, performance, recovery | UC-05, UC-06 |

Test management (requirements, risks, estimation, traceability, defect management, completion report) is shared.

Course: SE3002 Software Quality Engineering, Fall 2026, Section C, Department of Software Engineering, FAST-NUCES;
instructor: Ms. Anum Kaleem.

Constraints: one shared laptop (Windows 11, 16 logical CPUs, Docker Desktop with WSL 2); free and open-source tools
only; synthetic data; the topic change after the registration window was to be confirmed with the instructor (risk
PJ-04). Assumptions are listed in the test basis (Section 1.4, part 3).

## 6. How this report is organised

Chapters 1-2 define the system, requirements, plan and risks; Chapters 3-7 report each testing activity; Chapter 8
the CI quality gates; Chapter 9 defect management and metrics; Chapter 10 the completion report and the release
decision. The appendices hold the complete inventories (every generated API case, every executed test, every
mutant, per-function coverage), the screenshots of every automated use-case flow, the rubric audit and the
AI-use record. The project's working documents are included as report sections;
where their text names a source document (for example `white-box-testing.md §7`), the reference has been converted
to the section of this report that contains it.
