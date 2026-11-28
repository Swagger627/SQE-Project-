# ZAP Scanning Report

ZAP by [Checkmarx](https://checkmarx.com/).


## Summary of Alerts

| Risk Level | Number of Alerts |
| --- | --- |
| High | 0 |
| Medium | 1 |
| Low | 2 |
| Informational | 6 |




## Insights

| Level | Reason | Site | Description | Statistic |
| --- | --- | --- | --- | --- |
| Low | Warning |  | ZAP warnings logged - see the zap.log file for details | 247    |
| Info | Informational | http://weblate:8080 | Percentage of responses with status code 2xx | 98 % |
| Info | Informational | http://weblate:8080 | Percentage of responses with status code 3xx | 1 % |
| Info | Informational | http://weblate:8080 | Percentage of endpoints with content type application/javascript | 33 % |
| Info | Informational | http://weblate:8080 | Percentage of endpoints with content type application/json | 1 % |
| Info | Informational | http://weblate:8080 | Percentage of endpoints with content type font/woff2 | 14 % |
| Info | Informational | http://weblate:8080 | Percentage of endpoints with content type image/png | 7 % |
| Info | Informational | http://weblate:8080 | Percentage of endpoints with content type image/svg+xml | 1 % |
| Info | Informational | http://weblate:8080 | Percentage of endpoints with content type text/css | 21 % |
| Info | Informational | http://weblate:8080 | Percentage of endpoints with content type text/html | 17 % |
| Info | Informational | http://weblate:8080 | Percentage of endpoints with content type text/javascript | 1 % |
| Info | Informational | http://weblate:8080 | Percentage of endpoints with method GET | 91 % |
| Info | Informational | http://weblate:8080 | Percentage of endpoints with method POST | 8 % |
| Info | Informational | http://weblate:8080 | Count of total endpoints | 56    |
| Info | Informational | http://weblate:8080 | Percentage of slow responses | 4 % |







## Alerts

| Name | Risk Level | Number of Instances |
| --- | --- | --- |
| CSP: style-src unsafe-inline | Medium | Systemic |
| Cookie with SameSite Attribute None | Low | Systemic |
| X-Content-Type-Options Header Missing | Low | Systemic |
| Cookie Poisoning | Informational | 1 |
| Information Disclosure - Suspicious Comments | Informational | 32 |
| Modern Web Application | Informational | Systemic |
| Retrieved from Cache | Informational | Systemic |
| Session Management Response Identified | Informational | 8 |
| User Controllable HTML Element Attribute (Potential XSS) | Informational | 12 |




## Alert Detail



### [ CSP: style-src unsafe-inline ](https://www.zaproxy.org/docs/alerts/10055/)



##### Medium (High)

### Description

Content Security Policy (CSP) is an added layer of security that helps to detect and mitigate certain types of attacks. Including (but not limited to) Cross Site Scripting (XSS), and data injection attacks. These attacks are used for everything from data theft to site defacement or distribution of malware. CSP provides a set of standard HTTP headers that allow website owners to declare approved sources of content that browsers should be allowed to load on that page — covered types are JavaScript, CSS, HTML frames, fonts, images and embeddable objects such as Java applets, ActiveX, audio and video files.

* URL: http://weblate:8080/accounts/login/
  * Node Name: `http://weblate:8080/accounts/login/`
  * Method: `GET`
  * Parameter: `content-security-policy`
  * Attack: ``
  * Evidence: `default-src 'none'; style-src 'unsafe-inline' 'self'; img-src data: 'self'; script-src 'wasm-unsafe-eval' 'self'; connect-src 'self'; object-src 'none'; font-src 'self'; frame-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'; manifest-src 'self'; worker-src blob: 'self'`
  * Other Info: `style-src includes unsafe-inline.`
* URL: http://weblate:8080/projects/sqe-translation-test/sqe-interface-strings/es/
  * Node Name: `http://weblate:8080/projects/sqe-translation-test/sqe-interface-strings/es/`
  * Method: `GET`
  * Parameter: `content-security-policy`
  * Attack: ``
  * Evidence: `default-src 'none'; style-src 'unsafe-inline' 'self'; img-src data: 'self'; script-src 'wasm-unsafe-eval' 'self'; connect-src 'self'; object-src 'none'; font-src 'self'; frame-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'; manifest-src 'self'; worker-src blob: 'self'`
  * Other Info: `style-src includes unsafe-inline.`
* URL: http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/%3Fchecksum=fa64de40e4bb94f8
  * Node Name: `http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/ (checksum)`
  * Method: `GET`
  * Parameter: `content-security-policy`
  * Attack: ``
  * Evidence: `default-src 'none'; style-src 'unsafe-inline' 'self'; img-src data: 'self'; script-src 'wasm-unsafe-eval' 'self'; connect-src 'self'; object-src 'none'; font-src 'self'; frame-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'; manifest-src 'self'; worker-src blob: 'self'`
  * Other Info: `style-src includes unsafe-inline.`
* URL: http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/%3F&offset=1
  * Node Name: `http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/ (offset)(checksum,contentsum,csrfmiddlewaretoken,explanation,fuzzy,initial_state,review,save-stay,target_0,translationsum,unit_id)`
  * Method: `POST`
  * Parameter: `content-security-policy`
  * Attack: ``
  * Evidence: `default-src 'none'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; script-src 'self' 'wasm-unsafe-eval'; connect-src 'self'; object-src 'none'; font-src 'self'; frame-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'; manifest-src 'self'; worker-src blob: 'self'`
  * Other Info: `style-src includes unsafe-inline.`
* URL: http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/%3F&offset=1
  * Node Name: `http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/ (offset)(checksum,contentsum,csrfmiddlewaretoken,explanation,initial_state,review,save-stay,target_0,translationsum,unit_id)`
  * Method: `POST`
  * Parameter: `content-security-policy`
  * Attack: ``
  * Evidence: `default-src 'none'; style-src 'unsafe-inline' 'self'; img-src data: 'self'; script-src 'wasm-unsafe-eval' 'self'; connect-src 'self'; object-src 'none'; font-src 'self'; frame-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'; manifest-src 'self'; worker-src blob: 'self'`
  * Other Info: `style-src includes unsafe-inline.`

Instances: Systemic


### Solution

Ensure that your web server, application server, load balancer, etc. is properly configured to set the Content-Security-Policy header.

### Reference


* [ https://www.w3.org/TR/CSP/ ](https://www.w3.org/TR/CSP/)
* [ https://caniuse.com/#search=content+security+policy ](https://caniuse.com/#search=content+security+policy)
* [ https://content-security-policy.com/ ](https://content-security-policy.com/)
* [ https://github.com/HtmlUnit/htmlunit-csp ](https://github.com/HtmlUnit/htmlunit-csp)
* [ https://web.dev/articles/csp#resource-options ](https://web.dev/articles/csp#resource-options)


#### CWE Id: [ 693 ](https://cwe.mitre.org/data/definitions/693.html)


#### WASC Id: 15

#### Source ID: 3

### [ Cookie with SameSite Attribute None ](https://www.zaproxy.org/docs/alerts/10054/)



##### Low (Medium)

### Description

A cookie has been set with its SameSite attribute set to "none", which means that the cookie can be sent as a result of a 'cross-site' request. The SameSite attribute is an effective counter measure to cross-site request forgery, cross-site script inclusion, and timing attacks.

* URL: http://weblate:8080/js/flags/%3Flang=en
  * Node Name: `http://weblate:8080/js/flags/ (lang)`
  * Method: `GET`
  * Parameter: `django_language`
  * Attack: ``
  * Evidence: `set-cookie: django_language`
  * Other Info: ``
* URL: http://weblate:8080/js/i18n/
  * Node Name: `http://weblate:8080/js/i18n/`
  * Method: `GET`
  * Parameter: `django_language`
  * Attack: ``
  * Evidence: `set-cookie: django_language`
  * Other Info: ``
* URL: http://weblate:8080/projects/sqe-translation-test/sqe-interface-strings/es/
  * Node Name: `http://weblate:8080/projects/sqe-translation-test/sqe-interface-strings/es/`
  * Method: `GET`
  * Parameter: `django_language`
  * Attack: ``
  * Evidence: `set-cookie: django_language`
  * Other Info: ``
* URL: http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/%3Fchecksum=fa64de40e4bb94f8
  * Node Name: `http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/ (checksum)`
  * Method: `GET`
  * Parameter: `django_language`
  * Attack: ``
  * Evidence: `set-cookie: django_language`
  * Other Info: ``
* URL: http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/%3F&offset=1
  * Node Name: `http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/ (offset)(checksum,contentsum,csrfmiddlewaretoken,explanation,initial_state,review,save-stay,target_0,translationsum,unit_id)`
  * Method: `POST`
  * Parameter: `django_language`
  * Attack: ``
  * Evidence: `set-cookie: django_language`
  * Other Info: ``

Instances: Systemic


### Solution

Ensure that the SameSite attribute is set to either 'lax' or ideally 'strict' for all cookies.

### Reference


* [ https://datatracker.ietf.org/doc/html/draft-ietf-httpbis-cookie-same-site ](https://datatracker.ietf.org/doc/html/draft-ietf-httpbis-cookie-same-site)


#### CWE Id: [ 1275 ](https://cwe.mitre.org/data/definitions/1275.html)


#### WASC Id: 13

#### Source ID: 3

### [ X-Content-Type-Options Header Missing ](https://www.zaproxy.org/docs/alerts/10021/)



##### Low (Medium)

### Description

The Anti-MIME-Sniffing header X-Content-Type-Options was not set to 'nosniff'. This allows older versions of Internet Explorer and Chrome to perform MIME-sniffing on the response body, potentially causing the response body to be interpreted and displayed as a content type other than the declared content type. Current (early 2014) and legacy versions of Firefox will use the declared content type (if one is set), rather than performing MIME-sniffing.

* URL: http://weblate:8080/static/js/vendor/main.e08aad9a51c6.js
  * Node Name: `http://weblate:8080/static/js/vendor/main.e08aad9a51c6.js`
  * Method: `GET`
  * Parameter: `x-content-type-options`
  * Attack: ``
  * Evidence: ``
  * Other Info: `This issue still applies to error type pages (401, 403, 500, etc.) as those pages are often still affected by injection issues, in which case there is still concern for browsers sniffing pages away from their actual content type.
At "High" threshold this scan rule will not alert on client or server error responses.`
* URL: http://weblate:8080/static/styles/variables.d103f05a1c75.css
  * Node Name: `http://weblate:8080/static/styles/variables.d103f05a1c75.css`
  * Method: `GET`
  * Parameter: `x-content-type-options`
  * Attack: ``
  * Evidence: ``
  * Other Info: `This issue still applies to error type pages (401, 403, 500, etc.) as those pages are often still affected by injection issues, in which case there is still concern for browsers sniffing pages away from their actual content type.
At "High" threshold this scan rule will not alert on client or server error responses.`

Instances: Systemic


### Solution

Ensure that the application/web server sets the Content-Type header appropriately, and that it sets the X-Content-Type-Options header to 'nosniff' for all web pages.
If possible, ensure that the end user uses a standards-compliant and modern web browser that does not perform MIME-sniffing at all, or that can be directed by the web application/web server to not perform MIME-sniffing.

### Reference


* [ https://learn.microsoft.com/en-us/previous-versions/windows/internet-explorer/ie-developer/compatibility/gg622941(v=vs.85) ](https://learn.microsoft.com/en-us/previous-versions/windows/internet-explorer/ie-developer/compatibility/gg622941(v=vs.85))
* [ https://owasp.org/www-community/Security_Headers ](https://owasp.org/www-community/Security_Headers)


#### CWE Id: [ 693 ](https://cwe.mitre.org/data/definitions/693.html)


#### WASC Id: 15

#### Source ID: 3

### [ Cookie Poisoning ](https://www.zaproxy.org/docs/alerts/10029/)



##### Informational (Low)

### Description

This check looks at user-supplied input in query string parameters and POST data to identify where cookie parameters might be controlled. This is called a cookie poisoning attack, and becomes exploitable when an attacker can manipulate the cookie in various ways. In some cases this will not be exploitable, however, allowing URL parameters to set cookie values is generally considered a bug.

* URL: http://weblate:8080/js/flags/%3Flang=en
  * Node Name: `http://weblate:8080/js/flags/ (lang)`
  * Method: `GET`
  * Parameter: `lang`
  * Attack: ``
  * Evidence: ``
  * Other Info: `An attacker may be able to poison cookie values through URL parameters. Try injecting a semicolon to see if you can add cookie values (e.g. name=controlledValue;name=anotherValue;).

This was identified at:

http://weblate:8080/js/flags/?lang=en

User-input was found in the following cookie:
django_language=en; expires=Sat, 17 Apr 2027 17:04:28 GMT; HttpOnly; Max-Age=12096000; Path=/; SameSite=None

The user input was:
lang=en`


Instances: 1

### Solution

Do not allow user input to control cookie names and values. If some query string parameters must be set in cookie values, be sure to filter out semicolon's that can serve as name/value pair delimiters.

### Reference


* [ https://en.wikipedia.org/wiki/HTTP_cookie ](https://en.wikipedia.org/wiki/HTTP_cookie)
* [ https://cwe.mitre.org/data/definitions/565.html ](https://cwe.mitre.org/data/definitions/565.html)


#### CWE Id: [ 565 ](https://cwe.mitre.org/data/definitions/565.html)


#### WASC Id: 20

#### Source ID: 3

### [ Information Disclosure - Suspicious Comments ](https://www.zaproxy.org/docs/alerts/10027/)



##### Informational (Medium)

### Description

The response appears to contain suspicious comments which may help an attacker.

* URL: http://weblate:8080/accounts/login/
  * Node Name: `http://weblate:8080/accounts/login/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `the bootstrap modal where the image will appe`
  * Other Info: `The following pattern was used: \bWHERE\b and was detected in likely comment: "<!-- Creates the bootstrap modal where the image will appear -->", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/projects/sqe-translation-test/sqe-interface-strings/es/
  * Node Name: `http://weblate:8080/projects/sqe-translation-test/sqe-interface-strings/es/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `the bootstrap modal where the image will appe`
  * Other Info: `The following pattern was used: \bWHERE\b and was detected in likely comment: "<!-- Creates the bootstrap modal where the image will appear -->", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/settings/sqe-translation-test/
  * Node Name: `http://weblate:8080/settings/sqe-translation-test/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `the bootstrap modal where the image will appe`
  * Other Info: `The following pattern was used: \bWHERE\b and was detected in likely comment: "<!-- Creates the bootstrap modal where the image will appear -->", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/static/editor/base.19af91ac4a8c.js
  * Node Name: `http://weblate:8080/static/editor/base.19af91ac4a8c.js`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: ` disables insertion from related strings`
  * Other Info: `The following pattern was used: \bFROM\b and was detected 2 times, the first in likely comment: "// the latter also disables insertion from related strings", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/static/editor/base.19af91ac4a8c.js
  * Node Name: `http://weblate:8080/static/editor/base.19af91ac4a8c.js`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `ntifier: GPL-3.0-or-later`
  * Other Info: `The following pattern was used: \bLATER\b and was detected in likely comment: "// SPDX-License-Identifier: GPL-3.0-or-later", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/static/editor/full.4f891a934014.js
  * Node Name: `http://weblate:8080/static/editor/full.4f891a934014.js`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `/* Copy from glossary */`
  * Other Info: `The following pattern was used: \bFROM\b and was detected in likely comment: "/* Copy from glossary */", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/static/editor/full.4f891a934014.js
  * Node Name: `http://weblate:8080/static/editor/full.4f891a934014.js`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `/* Report source bug */`
  * Other Info: `The following pattern was used: \bBUG\b and was detected in likely comment: "/* Report source bug */", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/static/editor/full.4f891a934014.js
  * Node Name: `http://weblate:8080/static/editor/full.4f891a934014.js`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `ntifier: GPL-3.0-or-later`
  * Other Info: `The following pattern was used: \bLATER\b and was detected in likely comment: "// SPDX-License-Identifier: GPL-3.0-or-later", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/static/editor/full.4f891a934014.js
  * Node Name: `http://weblate:8080/static/editor/full.4f891a934014.js`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `ss strings once the user opens them */`
  * Other Info: `The following pattern was used: \bUSER\b and was detected in likely comment: "/* Keep the string details open across strings once the user opens them */", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/static/editor/tools/search.85bd7b7b2eca.js
  * Node Name: `http://weblate:8080/static/editor/tools/search.85bd7b7b2eca.js`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: ` there is no search query`
  * Other Info: `The following pattern was used: \bQUERY\b and was detected 4 times, the first in likely comment: "// or if there is no search query", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/static/editor/tools/search.85bd7b7b2eca.js
  * Node Name: `http://weblate:8080/static/editor/tools/search.85bd7b7b2eca.js`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `/ request since the user is still typing`
  * Other Info: `The following pattern was used: \bUSER\b and was detected 3 times, the first in likely comment: "// request since the user is still typing", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/static/editor/tools/search.85bd7b7b2eca.js
  * Node Name: `http://weblate:8080/static/editor/tools/search.85bd7b7b2eca.js`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `ntifier: GPL-3.0-or-later`
  * Other Info: `The following pattern was used: \bLATER\b and was detected in likely comment: "// SPDX-License-Identifier: GPL-3.0-or-later", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/static/js/bulk-accept-suggestions.3a23934caffd.js
  * Node Name: `http://weblate:8080/static/js/bulk-accept-suggestions.3a23934caffd.js`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `ntifier: GPL-3.0-or-later`
  * Other Info: `The following pattern was used: \bLATER\b and was detected in likely comment: "// SPDX-License-Identifier: GPL-3.0-or-later", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/static/js/bulk-accept-suggestions.3a23934caffd.js
  * Node Name: `http://weblate:8080/static/js/bulk-accept-suggestions.3a23934caffd.js`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `ying cannot recover from permission or reque`
  * Other Info: `The following pattern was used: \bFROM\b and was detected in likely comment: "/* Retrying cannot recover from permission or request errors */", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/static/js/date-range-picker.c052a534f3dc.js
  * Node Name: `http://weblate:8080/static/js/date-range-picker.c052a534f3dc.js`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: ` Read initial dates from data attributes (se`
  * Other Info: `The following pattern was used: \bFROM\b and was detected in likely comment: "/* Read initial dates from data attributes (set by ChangesView) */", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/static/js/date-range-picker.c052a534f3dc.js
  * Node Name: `http://weblate:8080/static/js/date-range-picker.c052a534f3dc.js`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `/** Select a preset range. */`
  * Other Info: `The following pattern was used: \bSELECT\b and was detected in likely comment: "/** Select a preset range. */", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/static/js/date-range-picker.c052a534f3dc.js
  * Node Name: `http://weblate:8080/static/js/date-range-picker.c052a534f3dc.js`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `ntifier: GPL-3.0-or-later`
  * Other Info: `The following pattern was used: \bLATER\b and was detected in likely comment: "// SPDX-License-Identifier: GPL-3.0-or-later", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/static/js/flag-editor.60b8afc6e57f.js
  * Node Name: `http://weblate:8080/static/js/flag-editor.60b8afc6e57f.js`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `/* Pre-populate from current value so ex`
  * Other Info: `The following pattern was used: \bFROM\b and was detected in likely comment: "/* Pre-populate from current value so existing flags render immediately,
     * without waiting for the catalog fetch to complet", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/static/js/flag-editor.60b8afc6e57f.js
  * Node Name: `http://weblate:8080/static/js/flag-editor.60b8afc6e57f.js`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `ntifier: GPL-3.0-or-later`
  * Other Info: `The following pattern was used: \bLATER\b and was detected in likely comment: "// SPDX-License-Identifier: GPL-3.0-or-later", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/static/js/keyboard-shortcuts.5331039a37f7.js
  * Node Name: `http://weblate:8080/static/js/keyboard-shortcuts.5331039a37f7.js`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `ntifier: GPL-3.0-or-later`
  * Other Info: `The following pattern was used: \bLATER\b and was detected in likely comment: "// SPDX-License-Identifier: GPL-3.0-or-later", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/static/js/screenshots/clipboard-paste.f06ebd2c6b60.js
  * Node Name: `http://weblate:8080/static/js/screenshots/clipboard-paste.f06ebd2c6b60.js`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `ntifier: GPL-3.0-or-later`
  * Other Info: `The following pattern was used: \bLATER\b and was detected in likely comment: "// SPDX-License-Identifier: GPL-3.0-or-later", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/static/js/screenshots/select.a5ebdd75fed7.js
  * Node Name: `http://weblate:8080/static/js/screenshots/select.a5ebdd75fed7.js`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `ntifier: GPL-3.0-or-later`
  * Other Info: `The following pattern was used: \bLATER\b and was detected in likely comment: "// SPDX-License-Identifier: GPL-3.0-or-later", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/static/js/urls.d74104e7acf9.js
  * Node Name: `http://weblate:8080/static/js/urls.d74104e7acf9.js`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `ntifier: GPL-3.0-or-later`
  * Other Info: `The following pattern was used: \bLATER\b and was detected in likely comment: "// SPDX-License-Identifier: GPL-3.0-or-later", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/static/loader-bootstrap.ecca15eb2818.js
  * Node Name: `http://weblate:8080/static/loader-bootstrap.ecca15eb2818.js`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `/* Username @-mention autocompl`
  * Other Info: `The following pattern was used: \bUSERNAME\b and was detected in likely comment: "/* Username @-mention autocompletion in markdown textareas */", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/static/loader-bootstrap.ecca15eb2818.js
  * Node Name: `http://weblate:8080/static/loader-bootstrap.ecca15eb2818.js`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `e some weird things from location hash`
  * Other Info: `The following pattern was used: \bFROM\b and was detected 7 times, the first in likely comment: "// Remove some weird things from location hash", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/static/loader-bootstrap.ecca15eb2818.js
  * Node Name: `http://weblate:8080/static/loader-bootstrap.ecca15eb2818.js`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `ntifier: GPL-3.0-or-later`
  * Other Info: `The following pattern was used: \bLATER\b and was detected in likely comment: "// SPDX-License-Identifier: GPL-3.0-or-later", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/static/loader-bootstrap.ecca15eb2818.js
  * Node Name: `http://weblate:8080/static/loader-bootstrap.ecca15eb2818.js`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `to the URL when the user clicks on a tab */`
  * Other Info: `The following pattern was used: \bUSER\b and was detected 2 times, the first in likely comment: "/* Add a hash to the URL when the user clicks on a tab */", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/static/loader-bootstrap.ecca15eb2818.js
  * Node Name: `http://weblate:8080/static/loader-bootstrap.ecca15eb2818.js`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `to translate source select */`
  * Other Info: `The following pattern was used: \bSELECT\b and was detected 4 times, the first in likely comment: "/* Auto translate source select */", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/%3Fchecksum=fa64de40e4bb94f8
  * Node Name: `http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/ (checksum)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `the bootstrap modal where the image will appe`
  * Other Info: `The following pattern was used: \bWHERE\b and was detected in likely comment: "<!-- Creates the bootstrap modal where the image will appear -->", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/%3F&offset=1
  * Node Name: `http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/ (offset)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `the bootstrap modal where the image will appe`
  * Other Info: `The following pattern was used: \bWHERE\b and was detected in likely comment: "<!-- Creates the bootstrap modal where the image will appear -->", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/%3F&offset=1
  * Node Name: `http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/ (offset)(checksum,contentsum,csrfmiddlewaretoken,explanation,fuzzy,initial_state,review,save-stay,target_0,translationsum,unit_id)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `the bootstrap modal where the image will appe`
  * Other Info: `The following pattern was used: \bWHERE\b and was detected in likely comment: "<!-- Creates the bootstrap modal where the image will appear -->", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/%3F&offset=1
  * Node Name: `http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/ (offset)(checksum,contentsum,csrfmiddlewaretoken,explanation,initial_state,review,save-stay,target_0,translationsum,unit_id)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `the bootstrap modal where the image will appe`
  * Other Info: `The following pattern was used: \bWHERE\b and was detected in likely comment: "<!-- Creates the bootstrap modal where the image will appear -->", see evidence field for the suspicious comment/snippet.`


Instances: 32

### Solution

Remove all comments that return information that may help an attacker and fix any underlying problems they refer to.

### Reference



#### CWE Id: [ 615 ](https://cwe.mitre.org/data/definitions/615.html)


#### WASC Id: 13

#### Source ID: 3

### [ Modern Web Application ](https://www.zaproxy.org/docs/alerts/10109/)



##### Informational (Medium)

### Description

The application appears to be a modern web application. If you need to explore it automatically then the Client Spider may well be more effective than the standard one.

* URL: http://weblate:8080/accounts/login/
  * Node Name: `http://weblate:8080/accounts/login/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `<a class="nav-link dropdown-toggle"
                   href="#"
                   role="button"
                   data-bs-toggle="dropdown"
                   id="projects-menu">Projects</a>`
  * Other Info: `Links have been found that do not have traditional href attributes, which is an indication that this is a modern web application.`
* URL: http://weblate:8080/projects/sqe-translation-test/sqe-interface-strings/es/
  * Node Name: `http://weblate:8080/projects/sqe-translation-test/sqe-interface-strings/es/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `<a class="nav-link dropdown-toggle"
                   href="#"
                   role="button"
                   data-bs-toggle="dropdown"
                   id="projects-menu">Projects</a>`
  * Other Info: `Links have been found that do not have traditional href attributes, which is an indication that this is a modern web application.`
* URL: http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/%3Fchecksum=fa64de40e4bb94f8
  * Node Name: `http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/ (checksum)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `<a class="nav-link dropdown-toggle"
                   href="#"
                   role="button"
                   data-bs-toggle="dropdown"
                   id="projects-menu">Projects</a>`
  * Other Info: `Links have been found that do not have traditional href attributes, which is an indication that this is a modern web application.`
* URL: http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/%3F&offset=1
  * Node Name: `http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/ (offset)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `<a class="nav-link dropdown-toggle"
                   href="#"
                   role="button"
                   data-bs-toggle="dropdown"
                   id="projects-menu">Projects</a>`
  * Other Info: `Links have been found that do not have traditional href attributes, which is an indication that this is a modern web application.`
* URL: http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/%3F&offset=1
  * Node Name: `http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/ (offset)(checksum,contentsum,csrfmiddlewaretoken,explanation,initial_state,review,save-stay,target_0,translationsum,unit_id)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `<a class="nav-link dropdown-toggle"
                   href="#"
                   role="button"
                   data-bs-toggle="dropdown"
                   id="projects-menu">Projects</a>`
  * Other Info: `Links have been found that do not have traditional href attributes, which is an indication that this is a modern web application.`

Instances: Systemic


### Solution

This is an informational alert and so no changes are required.

### Reference




#### Source ID: 3

### [ Retrieved from Cache ](https://www.zaproxy.org/docs/alerts/10050/)



##### Informational (Medium)

### Description

The content was retrieved from a shared cache. If the response data is sensitive, personal or user-specific, this may result in sensitive information being leaked. In some cases, this may even result in a user gaining complete control of the session of another user, depending on the configuration of the caching components in use in their environment. This is primarily an issue where caching servers such as "proxy" caches are configured on the local network. This configuration is typically found in corporate or educational environments, for instance.

* URL: http://weblate:8080/js/i18n/
  * Node Name: `http://weblate:8080/js/i18n/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `Age: 11`
  * Other Info: `The presence of the 'Age' header indicates that a HTTP/1.1 compliant caching server is in use.`
* URL: http://weblate:8080/js/i18n/
  * Node Name: `http://weblate:8080/js/i18n/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `Age: 13`
  * Other Info: `The presence of the 'Age' header indicates that a HTTP/1.1 compliant caching server is in use.`
* URL: http://weblate:8080/js/i18n/
  * Node Name: `http://weblate:8080/js/i18n/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `Age: 3`
  * Other Info: `The presence of the 'Age' header indicates that a HTTP/1.1 compliant caching server is in use.`
* URL: http://weblate:8080/js/i18n/
  * Node Name: `http://weblate:8080/js/i18n/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `Age: 5`
  * Other Info: `The presence of the 'Age' header indicates that a HTTP/1.1 compliant caching server is in use.`
* URL: http://weblate:8080/js/i18n/
  * Node Name: `http://weblate:8080/js/i18n/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `Age: 6`
  * Other Info: `The presence of the 'Age' header indicates that a HTTP/1.1 compliant caching server is in use.`

Instances: Systemic


### Solution

Validate that the response does not contain sensitive, personal or user-specific information. If it does, consider the use of the following HTTP response headers, to limit, or prevent the content being stored and retrieved from the cache by another user:
Cache-Control: no-cache, no-store, must-revalidate, private
Pragma: no-cache
Expires: 0
This configuration directs both HTTP 1.0 and HTTP 1.1 compliant caching servers to not store the response, and to not retrieve the response (without validation) from the cache, in response to a similar request.

### Reference


* [ https://datatracker.ietf.org/doc/html/rfc7234 ](https://datatracker.ietf.org/doc/html/rfc7234)
* [ https://datatracker.ietf.org/doc/html/rfc7231 ](https://datatracker.ietf.org/doc/html/rfc7231)
* [ https://www.rfc-editor.org/rfc/rfc9110.html ](https://www.rfc-editor.org/rfc/rfc9110.html)


#### CWE Id: [ 525 ](https://cwe.mitre.org/data/definitions/525.html)


#### Source ID: 3

### [ Session Management Response Identified ](https://www.zaproxy.org/docs/alerts/10112/)



##### Informational (Medium)

### Description

The given response has been identified as containing a session management token. The 'Other Info' field contains a set of header tokens that can be used in the Header Based Session Management Method. If the request is in a context which has a Session Management Method set to "Auto-Detect" then this rule will change the session management to use the tokens identified.

* URL: http://weblate:8080/accounts/login/
  * Node Name: `http://weblate:8080/accounts/login/`
  * Method: `GET`
  * Parameter: `sessionid`
  * Attack: ``
  * Evidence: `sessionid`
  * Other Info: `cookie:sessionid`
* URL: http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/%3Fchecksum=fa64de40e4bb94f8
  * Node Name: `http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/ (checksum)`
  * Method: `GET`
  * Parameter: `sessionid`
  * Attack: ``
  * Evidence: `sessionid`
  * Other Info: `cookie:sessionid`
* URL: http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/%3F&offset=1
  * Node Name: `http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/ (offset)`
  * Method: `GET`
  * Parameter: `sessionid`
  * Attack: ``
  * Evidence: `sessionid`
  * Other Info: `cookie:sessionid`
* URL: http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/%3F&offset=1
  * Node Name: `http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/ (offset)(checksum,contentsum,csrfmiddlewaretoken,explanation,fuzzy,initial_state,review,save,target_0,translationsum,unit_id)`
  * Method: `POST`
  * Parameter: `sessionid`
  * Attack: ``
  * Evidence: `sessionid`
  * Other Info: `cookie:sessionid`
* URL: http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/%3F&offset=1
  * Node Name: `http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/ (offset)(checksum,contentsum,csrfmiddlewaretoken,explanation,fuzzy,initial_state,review,save-stay,target_0,translationsum,unit_id)`
  * Method: `POST`
  * Parameter: `sessionid`
  * Attack: ``
  * Evidence: `sessionid`
  * Other Info: `cookie:sessionid`
* URL: http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/%3F&offset=1
  * Node Name: `http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/ (offset)(checksum,contentsum,csrfmiddlewaretoken,explanation,fuzzy,initial_state,save-stay,target_0,translationsum,unit_id)`
  * Method: `POST`
  * Parameter: `sessionid`
  * Attack: ``
  * Evidence: `sessionid`
  * Other Info: `cookie:sessionid`
* URL: http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/%3F&offset=1
  * Node Name: `http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/ (offset)(checksum,contentsum,csrfmiddlewaretoken,explanation,initial_state,review,save,target_0,translationsum,unit_id)`
  * Method: `POST`
  * Parameter: `sessionid`
  * Attack: ``
  * Evidence: `sessionid`
  * Other Info: `cookie:sessionid`
* URL: http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/%3F&offset=1
  * Node Name: `http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/ (offset)(checksum,contentsum,csrfmiddlewaretoken,explanation,initial_state,review,save-stay,target_0,translationsum,unit_id)`
  * Method: `POST`
  * Parameter: `sessionid`
  * Attack: ``
  * Evidence: `sessionid`
  * Other Info: `cookie:sessionid`


Instances: 8

### Solution

This is an informational alert rather than a vulnerability and so there is nothing to fix.

### Reference


* [ https://www.zaproxy.org/docs/desktop/addons/authentication-helper/session-mgmt-id/ ](https://www.zaproxy.org/docs/desktop/addons/authentication-helper/session-mgmt-id/)



#### Source ID: 3

### [ User Controllable HTML Element Attribute (Potential XSS) ](https://www.zaproxy.org/docs/alerts/10031/)



##### Informational (Low)

### Description

This check looks at user-supplied input in query string parameters and POST data to identify where certain HTML attribute values might be controlled. This provides hot-spot detection for XSS (cross-site scripting) that will require further review by a security analyst to determine exploitability.

* URL: http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/%3Fchecksum=fa64de40e4bb94f8
  * Node Name: `http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/ (checksum)`
  * Method: `GET`
  * Parameter: `checksum`
  * Attack: ``
  * Evidence: ``
  * Other Info: `User-controlled HTML attribute values were found. Try injecting special characters to see if XSS might be possible. The page at the following URL:

http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/?checksum=fa64de40e4bb94f8

appears to include user input in:
a(n) [input] tag [value] attribute

The user input found was:
checksum=fa64de40e4bb94f8

The user-controlled value was:
fa64de40e4bb94f8`
* URL: http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/%3F&offset=1
  * Node Name: `http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/ (offset)(checksum,contentsum,csrfmiddlewaretoken,explanation,fuzzy,initial_state,review,save-stay,target_0,translationsum,unit_id)`
  * Method: `POST`
  * Parameter: `checksum`
  * Attack: ``
  * Evidence: ``
  * Other Info: `User-controlled HTML attribute values were found. Try injecting special characters to see if XSS might be possible. The page at the following URL:

http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/?&offset=1

appears to include user input in:
a(n) [input] tag [value] attribute

The user input found was:
checksum=fa64de40e4bb94f8

The user-controlled value was:
fa64de40e4bb94f8`
* URL: http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/%3F&offset=1
  * Node Name: `http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/ (offset)(checksum,contentsum,csrfmiddlewaretoken,explanation,fuzzy,initial_state,review,save-stay,target_0,translationsum,unit_id)`
  * Method: `POST`
  * Parameter: `contentsum`
  * Attack: ``
  * Evidence: ``
  * Other Info: `User-controlled HTML attribute values were found. Try injecting special characters to see if XSS might be possible. The page at the following URL:

http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/?&offset=1

appears to include user input in:
a(n) [input] tag [value] attribute

The user input found was:
contentsum=fa64de40e4bb94f8

The user-controlled value was:
fa64de40e4bb94f8`
* URL: http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/%3F&offset=1
  * Node Name: `http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/ (offset)(checksum,contentsum,csrfmiddlewaretoken,explanation,fuzzy,initial_state,review,save-stay,target_0,translationsum,unit_id)`
  * Method: `POST`
  * Parameter: `fuzzy`
  * Attack: ``
  * Evidence: ``
  * Other Info: `User-controlled HTML attribute values were found. Try injecting special characters to see if XSS might be possible. The page at the following URL:

http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/?&offset=1

appears to include user input in:
a(n) [button] tag [aria-expanded] attribute

The user input found was:
fuzzy=False

The user-controlled value was:
false`
* URL: http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/%3F&offset=1
  * Node Name: `http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/ (offset)(checksum,contentsum,csrfmiddlewaretoken,explanation,fuzzy,initial_state,review,save-stay,target_0,translationsum,unit_id)`
  * Method: `POST`
  * Parameter: `initial_state`
  * Attack: ``
  * Evidence: ``
  * Other Info: `User-controlled HTML attribute values were found. Try injecting special characters to see if XSS might be possible. The page at the following URL:

http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/?&offset=1

appears to include user input in:
a(n) [svg] tag [height] attribute

The user input found was:
initial_state=20

The user-controlled value was:
20`
* URL: http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/%3F&offset=1
  * Node Name: `http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/ (offset)(checksum,contentsum,csrfmiddlewaretoken,explanation,fuzzy,initial_state,review,save-stay,target_0,translationsum,unit_id)`
  * Method: `POST`
  * Parameter: `review`
  * Attack: ``
  * Evidence: ``
  * Other Info: `User-controlled HTML attribute values were found. Try injecting special characters to see if XSS might be possible. The page at the following URL:

http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/?&offset=1

appears to include user input in:
a(n) [input] tag [value] attribute

The user input found was:
review=10

The user-controlled value was:
10`
* URL: http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/%3F&offset=1
  * Node Name: `http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/ (offset)(checksum,contentsum,csrfmiddlewaretoken,explanation,fuzzy,initial_state,review,save-stay,target_0,translationsum,unit_id)`
  * Method: `POST`
  * Parameter: `translationsum`
  * Attack: ``
  * Evidence: ``
  * Other Info: `User-controlled HTML attribute values were found. Try injecting special characters to see if XSS might be possible. The page at the following URL:

http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/?&offset=1

appears to include user input in:
a(n) [input] tag [value] attribute

The user input found was:
translationsum=243f52116c650ef7

The user-controlled value was:
243f52116c650ef7`
* URL: http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/%3F&offset=1
  * Node Name: `http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/ (offset)(checksum,contentsum,csrfmiddlewaretoken,explanation,initial_state,review,save-stay,target_0,translationsum,unit_id)`
  * Method: `POST`
  * Parameter: `checksum`
  * Attack: ``
  * Evidence: ``
  * Other Info: `User-controlled HTML attribute values were found. Try injecting special characters to see if XSS might be possible. The page at the following URL:

http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/?&offset=1

appears to include user input in:
a(n) [input] tag [value] attribute

The user input found was:
checksum=fa64de40e4bb94f8

The user-controlled value was:
fa64de40e4bb94f8`
* URL: http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/%3F&offset=1
  * Node Name: `http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/ (offset)(checksum,contentsum,csrfmiddlewaretoken,explanation,initial_state,review,save-stay,target_0,translationsum,unit_id)`
  * Method: `POST`
  * Parameter: `contentsum`
  * Attack: ``
  * Evidence: ``
  * Other Info: `User-controlled HTML attribute values were found. Try injecting special characters to see if XSS might be possible. The page at the following URL:

http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/?&offset=1

appears to include user input in:
a(n) [input] tag [value] attribute

The user input found was:
contentsum=fa64de40e4bb94f8

The user-controlled value was:
fa64de40e4bb94f8`
* URL: http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/%3F&offset=1
  * Node Name: `http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/ (offset)(checksum,contentsum,csrfmiddlewaretoken,explanation,initial_state,review,save-stay,target_0,translationsum,unit_id)`
  * Method: `POST`
  * Parameter: `initial_state`
  * Attack: ``
  * Evidence: ``
  * Other Info: `User-controlled HTML attribute values were found. Try injecting special characters to see if XSS might be possible. The page at the following URL:

http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/?&offset=1

appears to include user input in:
a(n) [svg] tag [height] attribute

The user input found was:
initial_state=20

The user-controlled value was:
20`
* URL: http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/%3F&offset=1
  * Node Name: `http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/ (offset)(checksum,contentsum,csrfmiddlewaretoken,explanation,initial_state,review,save-stay,target_0,translationsum,unit_id)`
  * Method: `POST`
  * Parameter: `review`
  * Attack: ``
  * Evidence: ``
  * Other Info: `User-controlled HTML attribute values were found. Try injecting special characters to see if XSS might be possible. The page at the following URL:

http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/?&offset=1

appears to include user input in:
a(n) [svg] tag [height] attribute

The user input found was:
review=20

The user-controlled value was:
20`
* URL: http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/%3F&offset=1
  * Node Name: `http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/ (offset)(checksum,contentsum,csrfmiddlewaretoken,explanation,initial_state,review,save-stay,target_0,translationsum,unit_id)`
  * Method: `POST`
  * Parameter: `translationsum`
  * Attack: ``
  * Evidence: ``
  * Other Info: `User-controlled HTML attribute values were found. Try injecting special characters to see if XSS might be possible. The page at the following URL:

http://weblate:8080/translate/sqe-translation-test/sqe-interface-strings/es/?&offset=1

appears to include user input in:
a(n) [input] tag [value] attribute

The user input found was:
translationsum=9db7874c312c839c

The user-controlled value was:
9db7874c312c839c`


Instances: 12

### Solution

Validate all input and sanitize output it before writing to any HTML attributes.

### Reference


* [ https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html ](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html)


#### CWE Id: [ 20 ](https://cwe.mitre.org/data/definitions/20.html)


#### WASC Id: 20

#### Source ID: 3


