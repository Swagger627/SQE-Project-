# ZAP Scanning Report

ZAP by [Checkmarx](https://checkmarx.com/).


## Summary of Alerts

| Risk Level | Number of Alerts |
| --- | --- |
| High | 0 |
| Medium | 1 |
| Low | 5 |
| Informational | 7 |




## Insights

| Level | Reason | Site | Description | Statistic |
| --- | --- | --- | --- | --- |
| Info | Informational | http://weblate:8080 | Percentage of responses with status code 2xx | 57 % |
| Info | Informational | http://weblate:8080 | Percentage of responses with status code 4xx | 42 % |
| Info | Informational | http://weblate:8080 | Percentage of endpoints with content type application/javascript | 11 % |
| Info | Informational | http://weblate:8080 | Percentage of endpoints with content type application/json | 1 % |
| Info | Informational | http://weblate:8080 | Percentage of endpoints with content type application/rss+xml | 4 % |
| Info | Informational | http://weblate:8080 | Percentage of endpoints with content type application/xml | 5 % |
| Info | Informational | http://weblate:8080 | Percentage of endpoints with content type image/png | 2 % |
| Info | Informational | http://weblate:8080 | Percentage of endpoints with content type image/svg+xml | 2 % |
| Info | Informational | http://weblate:8080 | Percentage of endpoints with content type text/css | 5 % |
| Info | Informational | http://weblate:8080 | Percentage of endpoints with content type text/html | 65 % |
| Info | Informational | http://weblate:8080 | Percentage of endpoints with content type text/javascript | 1 % |
| Info | Informational | http://weblate:8080 | Percentage of endpoints with content type text/plain | 1 % |
| Info | Informational | http://weblate:8080 | Percentage of endpoints with method GET | 68 % |
| Info | Informational | http://weblate:8080 | Percentage of endpoints with method POST | 31 % |
| Info | Informational | http://weblate:8080 | Count of total endpoints | 140    |
| Info | Informational | http://weblate:8080 | Percentage of slow responses | 74 % |







## Alerts

| Name | Risk Level | Number of Instances |
| --- | --- | --- |
| CSP: style-src unsafe-inline | Medium | Systemic |
| Cross-Origin-Embedder-Policy Header Missing or Invalid | Low | 2 |
| Cross-Origin-Resource-Policy Header Missing or Invalid | Low | Systemic |
| Permissions Policy Header Not Set | Low | Systemic |
| Timestamp Disclosure - Unix | Low | 2 |
| X-Content-Type-Options Header Missing | Low | Systemic |
| Authentication Request Identified | Informational | 1 |
| Information Disclosure - Sensitive Information in URL | Informational | 2 |
| Information Disclosure - Suspicious Comments | Informational | 22 |
| Modern Web Application | Informational | Systemic |
| Session Management Response Identified | Informational | 11 |
| Storable and Cacheable Content | Informational | Systemic |
| User Controllable HTML Element Attribute (Potential XSS) | Informational | 2 |




## Alert Detail



### [ CSP: style-src unsafe-inline ](https://www.zaproxy.org/docs/alerts/10055/)



##### Medium (High)

### Description

Content Security Policy (CSP) is an added layer of security that helps to detect and mitigate certain types of attacks. Including (but not limited to) Cross Site Scripting (XSS), and data injection attacks. These attacks are used for everything from data theft to site defacement or distribution of malware. CSP provides a set of standard HTTP headers that allow website owners to declare approved sources of content that browsers should be allowed to load on that page — covered types are JavaScript, CSS, HTML frames, fonts, images and embeddable objects such as Java applets, ActiveX, audio and video files.

* URL: http://weblate:8080/
  * Node Name: `http://weblate:8080/`
  * Method: `GET`
  * Parameter: `content-security-policy`
  * Attack: ``
  * Evidence: `default-src 'none'; style-src 'unsafe-inline' 'self'; img-src data: 'self'; script-src 'wasm-unsafe-eval' 'self'; connect-src 'self'; object-src 'none'; font-src 'self'; frame-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'; manifest-src 'self'; worker-src blob: 'self'`
  * Other Info: `style-src includes unsafe-inline.`
* URL: http://weblate:8080/engage/
  * Node Name: `http://weblate:8080/engage/`
  * Method: `GET`
  * Parameter: `content-security-policy`
  * Attack: ``
  * Evidence: `default-src 'none'; style-src 'unsafe-inline' 'self'; img-src data: 'self'; script-src 'wasm-unsafe-eval' 'self'; connect-src 'self'; object-src 'none'; font-src 'self'; frame-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'; manifest-src 'self'; worker-src blob: 'self'`
  * Other Info: `style-src includes unsafe-inline.`
* URL: http://weblate:8080/languages/
  * Node Name: `http://weblate:8080/languages/`
  * Method: `GET`
  * Parameter: `content-security-policy`
  * Attack: ``
  * Evidence: `default-src 'none'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; script-src 'self' 'wasm-unsafe-eval'; connect-src 'self'; object-src 'none'; font-src 'self'; frame-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'; manifest-src 'self'; worker-src blob: 'self'`
  * Other Info: `style-src includes unsafe-inline.`
* URL: http://weblate:8080/sitemap-*.xml$
  * Node Name: `http://weblate:8080/sitemap-*.xml$`
  * Method: `GET`
  * Parameter: `content-security-policy`
  * Attack: ``
  * Evidence: `default-src 'none'; style-src 'unsafe-inline' 'self'; img-src data: 'self'; script-src 'wasm-unsafe-eval' 'self'; connect-src 'self'; object-src 'none'; font-src 'self'; frame-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'; manifest-src 'self'; worker-src blob: 'self'`
  * Other Info: `style-src includes unsafe-inline.`
* URL: http://weblate:8080/sitemap.xml$
  * Node Name: `http://weblate:8080/sitemap.xml$`
  * Method: `GET`
  * Parameter: `content-security-policy`
  * Attack: ``
  * Evidence: `default-src 'none'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; script-src 'self' 'wasm-unsafe-eval'; connect-src 'self'; object-src 'none'; font-src 'self'; frame-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'; manifest-src 'self'; worker-src blob: 'self'`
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

### [ Cross-Origin-Embedder-Policy Header Missing or Invalid ](https://www.zaproxy.org/docs/alerts/90004/)



##### Low (Medium)

### Description

Cross-Origin-Embedder-Policy header is a response header that prevents a document from loading any cross-origin resources that don't explicitly grant the document permission (using CORP or CORS).

* URL: http://weblate:8080/sitemap-pages.xml
  * Node Name: `http://weblate:8080/sitemap-pages.xml`
  * Method: `GET`
  * Parameter: `Cross-Origin-Embedder-Policy`
  * Attack: ``
  * Evidence: ``
  * Other Info: ``
* URL: http://weblate:8080/sitemap.xml
  * Node Name: `http://weblate:8080/sitemap.xml`
  * Method: `GET`
  * Parameter: `Cross-Origin-Embedder-Policy`
  * Attack: ``
  * Evidence: ``
  * Other Info: ``


Instances: 2

### Solution

Ensure that the application/web server sets the Cross-Origin-Embedder-Policy header appropriately, and that it sets the Cross-Origin-Embedder-Policy header to 'require-corp' for documents.
If possible, ensure that the end user uses a standards-compliant and modern web browser that supports the Cross-Origin-Embedder-Policy header (https://caniuse.com/mdn-http_headers_cross-origin-embedder-policy).

### Reference


* [ https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cross-Origin-Embedder-Policy ](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cross-Origin-Embedder-Policy)


#### CWE Id: [ 693 ](https://cwe.mitre.org/data/definitions/693.html)


#### WASC Id: 14

#### Source ID: 3

### [ Cross-Origin-Resource-Policy Header Missing or Invalid ](https://www.zaproxy.org/docs/alerts/90004/)



##### Low (Medium)

### Description

Cross-Origin-Resource-Policy header is an opt-in header designed to counter side-channels attacks like Spectre. Resource should be specifically set as shareable amongst different origins.

* URL: http://weblate:8080/sitemap-pages.xml
  * Node Name: `http://weblate:8080/sitemap-pages.xml`
  * Method: `GET`
  * Parameter: `Cross-Origin-Resource-Policy`
  * Attack: ``
  * Evidence: ``
  * Other Info: ``
* URL: http://weblate:8080/sitemap.xml
  * Node Name: `http://weblate:8080/sitemap.xml`
  * Method: `GET`
  * Parameter: `Cross-Origin-Resource-Policy`
  * Attack: ``
  * Evidence: ``
  * Other Info: ``
* URL: http://weblate:8080/static/styles/date-range-picker.76907e30b6c5.css
  * Node Name: `http://weblate:8080/static/styles/date-range-picker.76907e30b6c5.css`
  * Method: `GET`
  * Parameter: `Cross-Origin-Resource-Policy`
  * Attack: ``
  * Evidence: ``
  * Other Info: ``
* URL: http://weblate:8080/static/styles/variables.d103f05a1c75.css
  * Node Name: `http://weblate:8080/static/styles/variables.d103f05a1c75.css`
  * Method: `GET`
  * Parameter: `Cross-Origin-Resource-Policy`
  * Attack: ``
  * Evidence: ``
  * Other Info: ``
* URL: http://weblate:8080/static/styles/vendor/tom-select.b74dd1ad472a.css
  * Node Name: `http://weblate:8080/static/styles/vendor/tom-select.b74dd1ad472a.css`
  * Method: `GET`
  * Parameter: `Cross-Origin-Resource-Policy`
  * Attack: ``
  * Evidence: ``
  * Other Info: ``

Instances: Systemic


### Solution

Ensure that the application/web server sets the Cross-Origin-Resource-Policy header appropriately, and that it sets the Cross-Origin-Resource-Policy header to 'same-origin' for all web pages.
'same-site' is considered as less secured and should be avoided.
If resources must be shared, set the header to 'cross-origin'.
If possible, ensure that the end user uses a standards-compliant and modern web browser that supports the Cross-Origin-Resource-Policy header (https://caniuse.com/mdn-http_headers_cross-origin-resource-policy).

### Reference


* [ https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cross-Origin-Embedder-Policy ](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cross-Origin-Embedder-Policy)


#### CWE Id: [ 693 ](https://cwe.mitre.org/data/definitions/693.html)


#### WASC Id: 14

#### Source ID: 3

### [ Permissions Policy Header Not Set ](https://www.zaproxy.org/docs/alerts/10063/)



##### Low (Medium)

### Description

Permissions Policy Header is an added layer of security that helps to restrict from unauthorized access or usage of browser/client features by web resources. This policy ensures the user privacy by limiting or specifying the features of the browsers can be used by the web resources. Permissions Policy provides a set of standard HTTP headers that allow website owners to limit which features of browsers can be used by the page such as camera, microphone, location, full screen etc.

* URL: http://weblate:8080/static/js/keyboard-shortcuts.5331039a37f7.js
  * Node Name: `http://weblate:8080/static/js/keyboard-shortcuts.5331039a37f7.js`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: ``
  * Other Info: ``
* URL: http://weblate:8080/static/js/vendor/bootstrap5.df72128ae672.js
  * Node Name: `http://weblate:8080/static/js/vendor/bootstrap5.df72128ae672.js`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: ``
  * Other Info: ``
* URL: http://weblate:8080/static/js/vendor/main.e08aad9a51c6.js
  * Node Name: `http://weblate:8080/static/js/vendor/main.e08aad9a51c6.js`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: ``
  * Other Info: ``
* URL: http://weblate:8080/static/js/vendor/tom-select.fd57064c0dec.js
  * Node Name: `http://weblate:8080/static/js/vendor/tom-select.fd57064c0dec.js`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: ``
  * Other Info: ``
* URL: http://weblate:8080/static/prism-weblatesearch.e6a6bb38a1b9.js
  * Node Name: `http://weblate:8080/static/prism-weblatesearch.e6a6bb38a1b9.js`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: ``
  * Other Info: ``

Instances: Systemic


### Solution

Ensure that your web server, application server, load balancer, etc. is configured to set the Permissions-Policy header.

### Reference


* [ https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Permissions-Policy ](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Permissions-Policy)
* [ https://developer.chrome.com/blog/feature-policy/ ](https://developer.chrome.com/blog/feature-policy/)
* [ https://scotthelme.co.uk/a-new-security-header-feature-policy/ ](https://scotthelme.co.uk/a-new-security-header-feature-policy/)
* [ https://w3c.github.io/webappsec-feature-policy/ ](https://w3c.github.io/webappsec-feature-policy/)
* [ https://www.smashingmagazine.com/2018/12/feature-policy/ ](https://www.smashingmagazine.com/2018/12/feature-policy/)


#### CWE Id: [ 693 ](https://cwe.mitre.org/data/definitions/693.html)


#### WASC Id: 15

#### Source ID: 3

### [ Timestamp Disclosure - Unix ](https://www.zaproxy.org/docs/alerts/10096/)



##### Low (Low)

### Description

A timestamp was disclosed by the application/web server. - Unix

* URL: http://weblate:8080/accounts/reset/
  * Node Name: `http://weblate:8080/accounts/reset/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `1795888997`
  * Other Info: `1795888997, which evaluates to: 2026-11-28 18:03:17.`
* URL: http://weblate:8080/contact/%3Ftopic=server
  * Node Name: `http://weblate:8080/contact/ (topic)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `1795888996`
  * Other Info: `1795888996, which evaluates to: 2026-11-28 18:03:16.`


Instances: 2

### Solution

Manually confirm that the timestamp data is not sensitive, and that the data cannot be aggregated to disclose exploitable patterns.

### Reference


* [ https://cwe.mitre.org/data/definitions/200.html ](https://cwe.mitre.org/data/definitions/200.html)


#### CWE Id: [ 497 ](https://cwe.mitre.org/data/definitions/497.html)


#### WASC Id: 13

#### Source ID: 3

### [ X-Content-Type-Options Header Missing ](https://www.zaproxy.org/docs/alerts/10021/)



##### Low (Medium)

### Description

The Anti-MIME-Sniffing header X-Content-Type-Options was not set to 'nosniff'. This allows older versions of Internet Explorer and Chrome to perform MIME-sniffing on the response body, potentially causing the response body to be interpreted and displayed as a content type other than the declared content type. Current (early 2014) and legacy versions of Firefox will use the declared content type (if one is set), rather than performing MIME-sniffing.

* URL: http://weblate:8080/static/styles/date-range-picker.76907e30b6c5.css
  * Node Name: `http://weblate:8080/static/styles/date-range-picker.76907e30b6c5.css`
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
* URL: http://weblate:8080/static/styles/vendor/tom-select.b74dd1ad472a.css
  * Node Name: `http://weblate:8080/static/styles/vendor/tom-select.b74dd1ad472a.css`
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

### [ Authentication Request Identified ](https://www.zaproxy.org/docs/alerts/10111/)



##### Informational (High)

### Description

The given request has been identified as an authentication request. The 'Other Info' field contains a set of key=value lines which identify any relevant fields. If the request is in a context which has an Authentication Method set to "Auto-Detect" then this rule will change the authentication to match the request identified.

* URL: http://weblate:8080/accounts/login/
  * Node Name: `http://weblate:8080/accounts/login/ ()(csrfmiddlewaretoken,next,password,username)`
  * Method: `POST`
  * Parameter: `username`
  * Attack: ``
  * Evidence: `password`
  * Other Info: `userParam=username
userValue=ZAP
passwordParam=password
referer=http://weblate:8080/accounts/login/?next=/engage/
csrfToken=csrfmiddlewaretoken`


Instances: 1

### Solution

This is an informational alert rather than a vulnerability and so there is nothing to fix.

### Reference


* [ https://www.zaproxy.org/docs/desktop/addons/authentication-helper/auth-req-id/ ](https://www.zaproxy.org/docs/desktop/addons/authentication-helper/auth-req-id/)



#### Source ID: 3

### [ Information Disclosure - Sensitive Information in URL ](https://www.zaproxy.org/docs/alerts/10024/)



##### Informational (Medium)

### Description

The request appeared to contain sensitive information leaked in the URL. This can violate PCI and most organizational compliance policies. You can configure the list of strings for this check to add or remove values specific to your environment.

* URL: http://weblate:8080/changes/%3Faction=60&end_date=2025-11-30&exclude_user=ZAP&period=ZAP&start_date=2025-11-01&user=ZAP
  * Node Name: `http://weblate:8080/changes/ (action,end_date,exclude_user,period,start_date,user)`
  * Method: `GET`
  * Parameter: `exclude_user`
  * Attack: ``
  * Evidence: `exclude_user`
  * Other Info: `The URL contains potentially sensitive information. The following string was found via the pattern: user
exclude_user`
* URL: http://weblate:8080/changes/%3Faction=60&end_date=2025-11-30&exclude_user=ZAP&period=ZAP&start_date=2025-11-01&user=ZAP
  * Node Name: `http://weblate:8080/changes/ (action,end_date,exclude_user,period,start_date,user)`
  * Method: `GET`
  * Parameter: `user`
  * Attack: ``
  * Evidence: `user`
  * Other Info: `The URL contains potentially sensitive information. The following string was found via the pattern: user
user`


Instances: 2

### Solution

Do not pass sensitive information in URIs.

### Reference



#### CWE Id: [ 598 ](https://cwe.mitre.org/data/definitions/598.html)


#### WASC Id: 13

#### Source ID: 3

### [ Information Disclosure - Suspicious Comments ](https://www.zaproxy.org/docs/alerts/10027/)



##### Informational (Medium)

### Description

The response appears to contain suspicious comments which may help an attacker.

* URL: http://weblate:8080/
  * Node Name: `http://weblate:8080/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `the bootstrap modal where the image will appe`
  * Other Info: `The following pattern was used: \bWHERE\b and was detected in likely comment: "<!-- Creates the bootstrap modal where the image will appear -->", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/$
  * Node Name: `http://weblate:8080/$`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `the bootstrap modal where the image will appe`
  * Other Info: `The following pattern was used: \bWHERE\b and was detected in likely comment: "<!-- Creates the bootstrap modal where the image will appear -->", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/contact/
  * Node Name: `http://weblate:8080/contact/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `the bootstrap modal where the image will appe`
  * Other Info: `The following pattern was used: \bWHERE\b and was detected in likely comment: "<!-- Creates the bootstrap modal where the image will appear -->", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/engage/
  * Node Name: `http://weblate:8080/engage/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `the bootstrap modal where the image will appe`
  * Other Info: `The following pattern was used: \bWHERE\b and was detected in likely comment: "<!-- Creates the bootstrap modal where the image will appear -->", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/exports/
  * Node Name: `http://weblate:8080/exports/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `the bootstrap modal where the image will appe`
  * Other Info: `The following pattern was used: \bWHERE\b and was detected in likely comment: "<!-- Creates the bootstrap modal where the image will appear -->", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/languages/
  * Node Name: `http://weblate:8080/languages/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `the bootstrap modal where the image will appe`
  * Other Info: `The following pattern was used: \bWHERE\b and was detected in likely comment: "<!-- Creates the bootstrap modal where the image will appear -->", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/projects/
  * Node Name: `http://weblate:8080/projects/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `the bootstrap modal where the image will appe`
  * Other Info: `The following pattern was used: \bWHERE\b and was detected in likely comment: "<!-- Creates the bootstrap modal where the image will appear -->", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/sitemap-*.xml$
  * Node Name: `http://weblate:8080/sitemap-*.xml$`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `the bootstrap modal where the image will appe`
  * Other Info: `The following pattern was used: \bWHERE\b and was detected in likely comment: "<!-- Creates the bootstrap modal where the image will appear -->", see evidence field for the suspicious comment/snippet.`
* URL: http://weblate:8080/sitemap.xml$
  * Node Name: `http://weblate:8080/sitemap.xml$`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `the bootstrap modal where the image will appe`
  * Other Info: `The following pattern was used: \bWHERE\b and was detected in likely comment: "<!-- Creates the bootstrap modal where the image will appear -->", see evidence field for the suspicious comment/snippet.`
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
* URL: http://weblate:8080/static/js/keyboard-shortcuts.5331039a37f7.js
  * Node Name: `http://weblate:8080/static/js/keyboard-shortcuts.5331039a37f7.js`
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
* URL: http://weblate:8080/widget/
  * Node Name: `http://weblate:8080/widget/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `the bootstrap modal where the image will appe`
  * Other Info: `The following pattern was used: \bWHERE\b and was detected in likely comment: "<!-- Creates the bootstrap modal where the image will appear -->", see evidence field for the suspicious comment/snippet.`


Instances: 22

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

* URL: http://weblate:8080/
  * Node Name: `http://weblate:8080/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `<a class="nav-link dropdown-toggle"
                   href="#"
                   role="button"
                   data-bs-toggle="dropdown"
                   id="projects-menu">Projects</a>`
  * Other Info: `Links have been found that do not have traditional href attributes, which is an indication that this is a modern web application.`
* URL: http://weblate:8080/engage/
  * Node Name: `http://weblate:8080/engage/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `<a class="nav-link dropdown-toggle"
                   href="#"
                   role="button"
                   data-bs-toggle="dropdown"
                   id="projects-menu">Projects</a>`
  * Other Info: `Links have been found that do not have traditional href attributes, which is an indication that this is a modern web application.`
* URL: http://weblate:8080/languages/
  * Node Name: `http://weblate:8080/languages/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `<a class="nav-link dropdown-toggle"
                   href="#"
                   role="button"
                   data-bs-toggle="dropdown"
                   id="projects-menu">Projects</a>`
  * Other Info: `Links have been found that do not have traditional href attributes, which is an indication that this is a modern web application.`
* URL: http://weblate:8080/sitemap-*.xml$
  * Node Name: `http://weblate:8080/sitemap-*.xml$`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `<a class="nav-link dropdown-toggle"
                   href="#"
                   role="button"
                   data-bs-toggle="dropdown"
                   id="projects-menu">Projects</a>`
  * Other Info: `Links have been found that do not have traditional href attributes, which is an indication that this is a modern web application.`
* URL: http://weblate:8080/sitemap.xml$
  * Node Name: `http://weblate:8080/sitemap.xml$`
  * Method: `GET`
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

### [ Session Management Response Identified ](https://www.zaproxy.org/docs/alerts/10112/)



##### Informational (Medium)

### Description

The given response has been identified as containing a session management token. The 'Other Info' field contains a set of header tokens that can be used in the Header Based Session Management Method. If the request is in a context which has a Session Management Method set to "Auto-Detect" then this rule will change the session management to use the tokens identified.

* URL: http://weblate:8080/
  * Node Name: `http://weblate:8080/`
  * Method: `GET`
  * Parameter: `sessionid`
  * Attack: ``
  * Evidence: `sessionid`
  * Other Info: `cookie:sessionid`
* URL: http://weblate:8080/$
  * Node Name: `http://weblate:8080/$`
  * Method: `GET`
  * Parameter: `sessionid`
  * Attack: ``
  * Evidence: `sessionid`
  * Other Info: `cookie:sessionid`
* URL: http://weblate:8080/contact/
  * Node Name: `http://weblate:8080/contact/`
  * Method: `GET`
  * Parameter: `sessionid`
  * Attack: ``
  * Evidence: `sessionid`
  * Other Info: `cookie:sessionid`
* URL: http://weblate:8080/contact/%3Ftopic=server
  * Node Name: `http://weblate:8080/contact/ (topic)`
  * Method: `GET`
  * Parameter: `sessionid`
  * Attack: ``
  * Evidence: `sessionid`
  * Other Info: `cookie:sessionid`
* URL: http://weblate:8080/engage/
  * Node Name: `http://weblate:8080/engage/`
  * Method: `GET`
  * Parameter: `sessionid`
  * Attack: ``
  * Evidence: `sessionid`
  * Other Info: `cookie:sessionid`
* URL: http://weblate:8080/exports/
  * Node Name: `http://weblate:8080/exports/`
  * Method: `GET`
  * Parameter: `sessionid`
  * Attack: ``
  * Evidence: `sessionid`
  * Other Info: `cookie:sessionid`
* URL: http://weblate:8080/languages/
  * Node Name: `http://weblate:8080/languages/`
  * Method: `GET`
  * Parameter: `sessionid`
  * Attack: ``
  * Evidence: `sessionid`
  * Other Info: `cookie:sessionid`
* URL: http://weblate:8080/projects/
  * Node Name: `http://weblate:8080/projects/`
  * Method: `GET`
  * Parameter: `sessionid`
  * Attack: ``
  * Evidence: `sessionid`
  * Other Info: `cookie:sessionid`
* URL: http://weblate:8080/sitemap-*.xml$
  * Node Name: `http://weblate:8080/sitemap-*.xml$`
  * Method: `GET`
  * Parameter: `sessionid`
  * Attack: ``
  * Evidence: `sessionid`
  * Other Info: `cookie:sessionid`
* URL: http://weblate:8080/sitemap.xml$
  * Node Name: `http://weblate:8080/sitemap.xml$`
  * Method: `GET`
  * Parameter: `sessionid`
  * Attack: ``
  * Evidence: `sessionid`
  * Other Info: `cookie:sessionid`
* URL: http://weblate:8080/widget/
  * Node Name: `http://weblate:8080/widget/`
  * Method: `GET`
  * Parameter: `sessionid`
  * Attack: ``
  * Evidence: `sessionid`
  * Other Info: `cookie:sessionid`


Instances: 11

### Solution

This is an informational alert rather than a vulnerability and so there is nothing to fix.

### Reference


* [ https://www.zaproxy.org/docs/desktop/addons/authentication-helper/session-mgmt-id/ ](https://www.zaproxy.org/docs/desktop/addons/authentication-helper/session-mgmt-id/)



#### Source ID: 3

### [ Storable and Cacheable Content ](https://www.zaproxy.org/docs/alerts/10049/)



##### Informational (Medium)

### Description

The response contents are storable by caching components such as proxy servers, and may be retrieved directly from the cache, rather than from the origin server by the caching servers, in response to similar requests from other users. If the response data is sensitive, personal or user-specific, this may result in sensitive information being leaked. In some cases, this may even result in a user gaining complete control of the session of another user, depending on the configuration of the caching components in use in their environment. This is primarily an issue where "shared" caching servers such as "proxy" caches are configured on the local network. This configuration is typically found in corporate or educational environments, for instance.

* URL: http://weblate:8080/sitemap-pages.xml
  * Node Name: `http://weblate:8080/sitemap-pages.xml`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `max-age=3600`
  * Other Info: ``
* URL: http://weblate:8080/sitemap.xml
  * Node Name: `http://weblate:8080/sitemap.xml`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `max-age=3600`
  * Other Info: ``
* URL: http://weblate:8080/static/styles/date-range-picker.76907e30b6c5.css
  * Node Name: `http://weblate:8080/static/styles/date-range-picker.76907e30b6c5.css`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `max-age=2592000`
  * Other Info: ``
* URL: http://weblate:8080/static/styles/variables.d103f05a1c75.css
  * Node Name: `http://weblate:8080/static/styles/variables.d103f05a1c75.css`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `max-age=2592000`
  * Other Info: ``
* URL: http://weblate:8080/static/styles/vendor/tom-select.b74dd1ad472a.css
  * Node Name: `http://weblate:8080/static/styles/vendor/tom-select.b74dd1ad472a.css`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `max-age=2592000`
  * Other Info: ``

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
* [ https://www.w3.org/Protocols/rfc2616/rfc2616-sec13.html ](https://www.w3.org/Protocols/rfc2616/rfc2616-sec13.html)


#### CWE Id: [ 524 ](https://cwe.mitre.org/data/definitions/524.html)


#### WASC Id: 13

#### Source ID: 3

### [ User Controllable HTML Element Attribute (Potential XSS) ](https://www.zaproxy.org/docs/alerts/10031/)



##### Informational (Low)

### Description

This check looks at user-supplied input in query string parameters and POST data to identify where certain HTML attribute values might be controlled. This provides hot-spot detection for XSS (cross-site scripting) that will require further review by a security analyst to determine exploitability.

* URL: http://weblate:8080/accounts/login/%3Fnext=/engage/
  * Node Name: `http://weblate:8080/accounts/login/ (next)`
  * Method: `GET`
  * Parameter: `next`
  * Attack: ``
  * Evidence: ``
  * Other Info: `User-controlled HTML attribute values were found. Try injecting special characters to see if XSS might be possible. The page at the following URL:

http://weblate:8080/accounts/login/?next=/engage/

appears to include user input in:
a(n) [input] tag [value] attribute

The user input found was:
next=/engage/

The user-controlled value was:
/engage/`
* URL: http://weblate:8080/search/-/-/en/%3Fq=state:%253E=translated
  * Node Name: `http://weblate:8080/search/-/-/en/ (q)`
  * Method: `GET`
  * Parameter: `q`
  * Attack: ``
  * Evidence: ``
  * Other Info: `User-controlled HTML attribute values were found. Try injecting special characters to see if XSS might be possible. The page at the following URL:

http://weblate:8080/search/-/-/en/?q=state:%3E=translated

appears to include user input in:
a(n) [a] tag [data-field] attribute

The user input found was:
q=state:>=translated

The user-controlled value was:
state:>=translated`


Instances: 2

### Solution

Validate all input and sanitize output it before writing to any HTML attributes.

### Reference


* [ https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html ](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html)


#### CWE Id: [ 20 ](https://cwe.mitre.org/data/definitions/20.html)


#### WASC Id: 20

#### Source ID: 3


