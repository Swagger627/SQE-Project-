# SQE test image: the pinned Weblate runtime image plus pinned test tools.
# The base is the exact image the local stack runs (same digest as deploy/weblate/docker-compose.yml), so tests use
# the same Python 3.14, Django and requests versions as the application. Versions of added tools are taken from
# upstream/weblate/pyproject.toml ([dependency-groups] test) where Weblate pins them.
#   Phase 03: pytest for the API tests (HTTP only; requests is already in the base image).
#   Later phases add the rest of the pinned test group (pytest-django, coverage, ...) and Cosmic Ray here.
FROM weblate/weblate:2026.11.2.0@sha256:559bb57e2cae8471386ac646cb852c615996d199d02a3f8894d004acb03a1b77

USER root
RUN uv pip install --python /app/venv/bin/python --no-cache "pytest==9.2.0"
USER weblate

WORKDIR /work
ENTRYPOINT []
CMD ["/app/venv/bin/python", "-m", "pytest", "--version"]
