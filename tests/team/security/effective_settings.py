# Prints the effective security-relevant Django settings of the running Weblate container (configuration review,
# docs/security-testing.md §3). Run by ./scripts/security.ps1 controls through `weblate shell`; prints no secrets.
from django.conf import settings

NAMES = [
    'DEBUG', 'ENABLE_HTTPS', 'ALLOWED_HOSTS',
    'SESSION_COOKIE_HTTPONLY', 'SESSION_COOKIE_SECURE', 'SESSION_COOKIE_SAMESITE', 'SESSION_COOKIE_AGE',
    'CSRF_USE_SESSIONS', 'CSRF_COOKIE_HTTPONLY', 'CSRF_COOKIE_SECURE', 'CSRF_FAILURE_VIEW',
    'X_FRAME_OPTIONS', 'SECURE_CONTENT_TYPE_NOSNIFF', 'SECURE_REFERRER_POLICY', 'SECURE_SSL_REDIRECT',
    'SECURE_HSTS_SECONDS', 'RATELIMIT_ATTEMPTS', 'RATELIMIT_WINDOW', 'RATELIMIT_LOCKOUT', 'AUTH_LOCK_ATTEMPTS',
    'API_RATELIMIT_ANON', 'API_RATELIMIT_USER', 'REGISTRATION_OPEN', 'REQUIRE_LOGIN',
]
for name in NAMES:
    print(f'SQE_SETTING {name} = {getattr(settings, name, "<not set>")!r}')
print('SQE_SETTING AUTH_PASSWORD_VALIDATORS =', [v['NAME'].rsplit('.', 1)[-1] for v in settings.AUTH_PASSWORD_VALIDATORS])
