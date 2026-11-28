# Defensive security testing (Phase 06, owner Student 3)

Scope: W1 (translate) and W2 (review) on the pinned Weblate 2026.11.2 stack (127.0.0.1:8080, HTTP only, loopback
bind), the SQE fixture and its four roles (translator, reviewer, non-member `sqe_outsider`, anonymous). Only
defensive, non-destructive techniques are used: role-access checks with read-back, a **passive** OWASP ZAP scan
(no active attacks), a review of security controls in source and configuration that is then checked over HTTP, and
a dependency audit. Gate G7 and release criterion RC-01 (release-criteria.md), requirement NFR-03 and risk PR-13.

| Tool | Version (pinned) | Run with |
|---|---|---|
| Playwright (browser access checks) | 1.65.1, image `sqe-weblate-browser:1.65.1` | `./scripts/browser.ps1 test` (container) and `-Desktop` (Edge, real screenshots) |
| pytest (control and API access checks) | 9.2.0, image `sqe-weblate-test:2026.11.2` | `./scripts/security.ps1 controls` |
| OWASP ZAP | 2.17.0, `zaproxy/zap-stable@sha256:9624669d…f328af` | `./scripts/security.ps1 zap-baseline`, `zap-flows` |
| pip-audit | 2.10.0 in `python:3.13-slim@sha256:168d3a5d…e82a7` (OSV / PyPI advisory data on 2026-11-28) | `./scripts/security.ps1 audit` |

After every command the fixture is reset to its baseline, and the anonymous API throttle and the per-address login
lockout that the scans and SC-06 use up are cleared in the cache (only keys `weblate:1:throttle_anon_*` and
`*ratelimit-ip-login-*`), so later tests start from Weblate's normal limits.

## 1. Results at a glance

| Item | Result | Evidence |
|---|---|---|
| Role-access decisions (RC-01): API 20 + browser 10 | **30 / 30 match the matrix** (100%), 0 unauthorised approvals or changes | §2 |
| Security controls reviewed and checked (G7 needs ≥ 2) | **7 controls, 7 / 7 checks passed** (SC-01…SC-07) | §3 |
| ZAP baseline (anonymous spider + passive) | 0 FAIL, 12 WARN (types), 56 PASS; no High alert | §4 |
| ZAP passive proxy during the signed-in workflows | 47 / 47 Playwright tests passed through ZAP, 1,747 requests recorded; no High alert, 1 Medium, 2 Low types | §4 |
| Dependency audit (219 installed Python distributions) | 1 known vulnerability (msgpack 1.2.1, CVE-2026-114613), not reachable from user input; documented decision | §5 |
| Gate G7 | **MET** | release-criteria.md |

## 2. Role-access matrix (executed)

The planned matrix is test-design.md §7. Every decision is checked with a read-back of the unit or setting
afterwards, so a refused request that still changed something would fail the test.

| Action | Translator | Reviewer | Non-member (`sqe_outsider`) | Anonymous |
|---|---|---|---|---|
| View the SQE translation | allow (API 200) | allow (API 200) | **deny**: API 404 (API-W1-06 outsider-read); browser 404, no editor (PW-SEC-05) | **deny**: API 404 (anonymous-read); browser 404, no editor (PW-SEC-04, UC-05-E2) |
| Save a translation (state 20) | allow (API-ST-T01; UC-01-M) | allow (DT-02 R1, R3) | **deny** 404 (outsider-write) | **deny** 401 (anonymous-write) |
| Approve (state 30) | **deny**: API 400 (DT-01 R2); browser: forced `review=30` is stored as 20, never 30 (PW-SEC-01) | allow: API 200 (DT-01 R1); browser 30 (PW-SEC-03) | deny (cannot reach the unit) | deny |
| Change an approved unit | **deny**: API 403 (DT-02 R2); browser forced submit refused, unchanged (PW-SEC-02, UC-05-E1) | allow (DT-02 R1; UC-05-A1) | deny | deny |
| Change project settings (review switch) | **deny**: API 403 (API-SEC-01); settings page 404 (PW-SEC-06) | **deny**: API 403 (API-SEC-02); settings page 404 (PW-SEC-07) | deny | deny |
| Delete a unit | **deny** API 403 (API-SEC-03) | **deny** API 403 (API-SEC-04), confirmed (was "to confirm") | deny | deny |

DT-01 R3/R4 (review turned off: approval refused for both roles) and DT-02 R3-R8 (review off or unit not approved:
editing allowed for both roles) complete the permission decision tables.

**Counting for RC-01.**

| Level | Tests | Planned | Passed | Run |
|---|---|---|---|---|
| API | DT-01 R1-R4 (4), DT-02 R1-R8 (8), API-W1-06 no access without rights (4) | 16 | 16 | Phase 03 run 6, `evidence/phase03/12_junit_run6.xml` |
| API | API-SEC-01…04 (settings and delete, translator and reviewer) | 4 | 4 | Phase 06, `evidence/phase06/security/junit_controls.xml` |
| Browser | PW-SEC-01…07 | 7 | 7 | Phase 06, `evidence/phase06/browser/junit_desktop.xml` |
| Browser | UC-05-E1 (forced POST), UC-05-E2 (anonymous), UC-06-E2 (expired session) | 3 | 3 | Phase 05 run 5 and Phase 06 regression |
| **Total** | | **30** | **30 (100%)** | 0 unauthorised approvals or changes to approved units |

**Design note on 404 versus 403.** The settings page answers **404**, not 403, to users without the settings
permission (`S/trans/views/settings.py` L110-111 raise `Http404`), and private projects are hidden from
non-members the same way (FR-06). The API answers the same settings change with 403. Both are refusals; the
browser tests expect 404 for this reason.

**PW-SEC-01 in detail.** The translator's editor has no review radio buttons: `review` is a hidden input
(`S/trans/forms.py` L848-851). The test sets it to 30 by hand and saves. The server only reads `review` for users
with `unit.review` (L910-919); for the translator the text is saved and the state becomes 20. So the translator
can change the text, as the matrix allows, but can never approve.

## 3. Security controls: source and configuration review, then checked over HTTP

The effective settings were read from the running container (`evidence/phase06/security/effective_settings.txt`)
and compared with the source (`S/settings_docker.py`). Each control then has an automated check
(`tests/team/security/test_controls.py`).

| ID | Control | Where it is set | Effective value | Check over HTTP | Result |
|---|---|---|---|---|---|
| SC-01 | Session cookie protected from scripts and cross-site requests; CSRF token not in a cookie | `settings_docker.py` L1198-1205, L1218 | `SESSION_COOKIE_HTTPONLY=True`, `SESSION_COOKIE_SAMESITE='Lax'`, `CSRF_USE_SESSIONS=True`, `SESSION_COOKIE_SECURE=False` | `sessionid` has HttpOnly and SameSite=Lax (on the sign-in form and after sign-in); no `csrftoken` cookie exists | PASS |
| SC-02 | CSRF protection on the editor form | Django CSRF middleware, `CSRF_FAILURE_VIEW` | session-stored token | signed-in POST without the token → **403**, unit unchanged | PASS |
| SC-03 | Cross-origin form posts refused | Django origin check | - | POST with a valid token but `Origin: http://attacker.example` → **403**, unchanged; the same POST from the site's own origin → 200 and saved (control) | PASS |
| SC-04 | Browser security headers | L1210, L1270-1276; CSP L763-779 | `X_FRAME_OPTIONS='DENY'`, nosniff, `same-origin`, CSP with `frame-ancestors 'none'`, `script-src 'self' 'wasm-unsafe-eval'` | editor page sends all four headers; no HSTS on plain HTTP (by design, L1274) | PASS |
| SC-05 | API token authentication | DRF token auth | - | invalid token → **401** `authentication_failed`, no data | PASS |
| SC-06 | Sign-in brute-force protection | `utils/ratelimit.py` L62-97, `accounts/forms.py` L1033 and L1076 | 5 attempts per address in 300 s, 600 s lockout; successful sign-ins are not counted | attempts 1-5 "Please enter the correct username and password", attempt 6 "Too many authentication attempts"; during the lockout even the **correct** translator password is refused | PASS |
| SC-07 | API throttling for the tested roles | L1434-1437; `api/throttling.py` | translator 5000/hour, anonymous 100/day (only the admin setup account has an override, environment.md §8) | `X-RateLimit-Limit` 5000 (translator) and 100 (anonymous) | PASS |

**Configuration findings (accepted for this local test deployment, listed for a production deployment).**
`ENABLE_HTTPS=False`, so `SESSION_COOKIE_SECURE` and HSTS are off. `ALLOWED_HOSTS=['*']` (environment variable
`WEBLATE_ALLOWED_HOSTS`). Both are acceptable only because the port is bound to 127.0.0.1 (deploy/weblate,
environment.md). A real deployment must set `WEBLATE_ENABLE_HTTPS=1` and an explicit host list. `DEBUG=False`,
registration closed, five password validators active (`effective_settings.txt`).

## 4. OWASP ZAP passive scans

Two passive scans, no active scanning (no attack payloads are sent):

- **Baseline** (`zap-baseline.py -t http://weblate:8080/ -m 3`): ZAP spiders the site as an anonymous visitor
  for up to 3 minutes and scans every response passively. Result: **FAIL-NEW 0, WARN-NEW 12, PASS 56**.
- **Workflows through the proxy:** ZAP runs as a proxy and the whole Playwright suite (W1/W2 signed in as
  translator and reviewer, plus non-member and anonymous) runs through it. **47 / 47 tests passed**; ZAP recorded
  **1,747 requests** to `http://weblate:8080`, so the signed-in editor and review pages, their POSTs and the API
  calls they make were all scanned.

| Alert (ZAP id) | Risk (confidence) | Baseline | Workflows | Where | Triage |
|---|---|---|---|---|---|
| CSP: style-src unsafe-inline (10055) | Medium (High) | 5 | 5 | every HTML page | Upstream design: `style-src 'unsafe-inline' 'self'` because the templates use inline styles. `script-src` has no `unsafe-inline`, `object-src`/`frame-src` are `'none'`, so script injection stays blocked. Accepted, recorded as **OBS-17** |
| X-Content-Type-Options header missing (10021) | Low (Medium) | 3 | 2 | `/static/*` CSS and JS only (served by nginx in the image) | Static files are sent with the correct `Content-Type`; every Django page has `nosniff` (SC-04). Hardening suggestion for the image's nginx: **OBS-18** |
| Permissions-Policy header not set (10063) | Low (Medium) | 5 | 0 | static JS | Hardening header, no feature of W1/W2 needs it. Part of OBS-18 |
| Cross-Origin-Embedder/Resource-Policy missing (90004) | Low (Medium) | 2 + 5 | 0 | static files, sitemap | Isolation headers are not needed by this application. Part of OBS-18 |
| Cookie with SameSite attribute None (10054) | Low (Medium) | 0 | 5 | `django_language` cookie (signed-in pages) | Effective `LANGUAGE_COOKIE_SAMESITE=None` (Django default). The cookie only holds the interface language code; the session cookie is `Lax` (SC-01). Accepted: **OBS-19** |
| Timestamp disclosure - Unix (10096) | Low (Low) | 2 | 0 | `/accounts/reset/`, `/contact/` | The numbers are the forms' own time stamps (current time), not sensitive. False positive |
| Information disclosure - sensitive information in URL (10024) | Informational | 2 | 0 | `/changes/?user=ZAP…` | ZAP's own spider filled the `user` filter with "ZAP"; no credential in a URL. False positive |
| User controllable HTML element attribute (10031) | Informational (Low) | 2 | 12 | editor form hidden fields (`checksum`, `contentsum`, …) | Form values echoed into hidden inputs, escaped by the Django templates; a passive hint, no injection observed. No action |
| Suspicious comments (10027), Session management response (10112), Retrieved from cache / storable content (10050, 10049), Modern web application (10109), Authentication request (10111), Cookie poisoning (10029) | Informational | - | - | various | Informational only; no action |

No High-risk alert in either scan. The full reports are `evidence/phase06/zap/zap_baseline.html` and
`zap_flows.html` (Figures 6.2, 6.3).

## 5. Dependency audit

`pip-audit` checked the **219** Python distributions installed in the pinned Weblate image (exact list taken from
the running container: `evidence/phase06/audit/weblate_installed.txt`) against the advisory database.

| Package | Installed | Advisory | Fixed in | Who uses it in Weblate | Reachable from user input? | Decision |
|---|---|---|---|---|---|---|
| msgpack | 1.2.1 (pinned by Weblate, `pyproject.toml` L179) | CVE-2026-114613: the C extension leaks the decoded value when a map key is rejected, and a stale parser reference in the streaming `Unpacker` can cause a use-after-free; denial of service when **attacker-controlled** MessagePack is decoded | 1.2.3 | kombu (Celery messages; Weblate's broker uses JSON), django-redis (no msgpack serializer configured: `settings_docker.py` sets none), borgbackup (Weblate's own backup archives) | No: none of these decodes data from HTTP requests | **Accepted for the test environment, documented (NFR-03).** Recommendation: upgrade the pin to msgpack 1.2.3 in the next Weblate image. Recorded as dependency finding **OBS-20**; not a W1/W2 defect |

No other known vulnerability. NFR-03 ("no known high-severity vulnerabilities without a documented decision") is
met: the one finding has a documented decision.

## 6. Figures

All are real 1920×1080 full-screen captures of the laptop (`evidence/phase06/screenshots/`), unedited.

![Figure 6.1](../evidence/phase06/screenshots/p06-01-security-controls.png)

*Figure 6.1. `./scripts/security.ps1 controls`: API-SEC-01…04 and SC-01…SC-07, 11 passed; the effective security
settings of the running container follow. Full output: `p06-01-security-controls.txt`.*

![Figure 6.2](../evidence/phase06/screenshots/p06-02-zap-baseline.png)

*Figure 6.2. OWASP ZAP baseline report (anonymous spider, passive only): alert summary, no High alert.*

![Figure 6.3](../evidence/phase06/screenshots/p06-03-zap-flows.png)

*Figure 6.3. OWASP ZAP report of the passive proxy scan during the signed-in Playwright workflows.*

![Figure 6.4](../evidence/phase06/screenshots/p06-04-pip-audit.png)

*Figure 6.4. `./scripts/security.ps1 audit`: 219 distributions checked, 1 known vulnerability (msgpack 1.2.1).*

The browser access decisions PW-SEC-01…07 were captured in the desktop run (Microsoft Edge, 47 / 47 passed,
`evidence/phase06/browser/desktop_run.txt`, JUnit `junit_desktop.xml`); all their screenshots are in
`evidence/phase06/browser/screenshots/security/`. Two of them:

![Figure 6.7](../evidence/phase06/browser/screenshots/security/pw-sec-01-translator-forces-an-approval-review-30-stored-as-/02-after-save.png)

*Figure 6.7. PW-SEC-01: after the translator set the hidden review field to 30 by hand and saved, the new text
"Bienvenidos" is saved; the translator's editor shows no review state, and the API read-back gives state 20, not
30 (JUnit property `observed`).*

![Figure 6.8](../evidence/phase06/browser/screenshots/security/pw-sec-06-translator-opens-the-project-settings-denied/01-translator-project-settings.png)

*Figure 6.8. PW-SEC-06: the translator opens the project settings URL and gets "Page Not Found" (404); no settings
form is shown.*

## 7. Conclusions

- Authorisation for W1/W2 is enforced on the server: every one of the 30 access decisions matched the matrix,
  including requests forced past the user interface (PW-SEC-01, PW-SEC-02, UC-05-E1). **RC-01 is met.**
- The session and CSRF design is stronger than Django's defaults (token kept in the session; cross-origin posts
  refused). Brute-force protection and API throttling are active for the tested roles.
- The passive scans found no High issue. The findings are hardening items for the deployment (static-file headers,
  inline styles in the CSP, the language cookie) and two false positives. They stay observations (OBS-17 to
  OBS-20) and go to triage in Phase 08 with the defect candidates.
- Limits: passive scanning only (no active attack scan, by design); one machine; HTTP only, so the HTTPS
  settings (Secure cookies, HSTS) could only be reviewed, not observed.
