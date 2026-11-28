FROM weblate/weblate:2026.11.2.0@sha256:559bb57e2cae8471386ac646cb852c615996d199d02a3f8894d004acb03a1b77
USER root
# Phase 03 (API tests): pytest, Weblate's own pin.
# Phase 04 (white-box): the rest of Weblate's pinned `test` group that the tests use (upstream/weblate/pyproject.toml),
# plus Cosmic Ray for mutation testing.
RUN uv pip install --python /app/venv/bin/python --no-cache \
        "pytest==9.2.0" \
        "pytest-django==4.14.0" \
        "coverage==7.17.3" \
        "pytest-cov==7.1.0" \
        "pytest-xdist==3.8.0" \
        "hypothesis==6.170.15" \
        "responses==0.26.3" \
        "standardwebhooks==1.1.0" \
        "cosmic-ray==8.9.0"
USER weblate
WORKDIR /work
ENTRYPOINT []
CMD ["/app/venv/bin/python", "-m", "pytest", "--version"]
