# Minimal test image for our own tests (tests/team/) against the pinned InvenTree backend.
#
# Base: the official image of the same release, pinned by digest. Its backend source is identical
# to upstream/InvenTree/src/backend (Phase 04B check: all 686 .py files matched), and it already
# contains Python 3.14.10 and all InvenTree runtime dependencies.
# We add only the test tools. pytest, pytest-django and coverage use the same versions as
# upstream/InvenTree/src/backend/requirements-dev-3.14.txt; cosmic-ray is for mutation testing.
#
# Build:  docker build -t sqe-inventree-test:1.7.3 docker/test
# Run:    see scripts/run_team_tests.ps1 (the repository is mounted at /work; nothing is copied in)

FROM inventree/inventree:1.7.3@sha256:bd58a1d1891dac39a19b5c40a7fa6bd9fc4d6752ae0bd69da4582a4afce5dfb7

RUN pip install --no-cache-dir \
        pytest==9.1.1 \
        pytest-django==4.14.0 \
        "coverage[toml]==7.17.0" \
        cosmic-ray==8.9.0

# Isolated, throw-away test configuration: SQLite (pytest-django creates its own test database),
# no cache server, no plugins, and config/secret/media paths kept inside the container.
ENV INVENTREE_DB_ENGINE=sqlite3 \
    INVENTREE_DB_NAME=/tmp/inventree-test.sqlite3 \
    INVENTREE_CACHE_ENABLED=False \
    INVENTREE_PLUGINS_ENABLED=False \
    INVENTREE_CONFIG_FILE=/tmp/inventree-test-config.yaml \
    INVENTREE_SECRET_KEY_FILE=/tmp/inventree-test-secret.txt \
    INVENTREE_MEDIA_ROOT=/tmp/media \
    INVENTREE_STATIC_ROOT=/tmp/static \
    INVENTREE_LOG_LEVEL=WARNING \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /work
# The base image starts the InvenTree server through init.sh; the test image starts a shell command instead.
ENTRYPOINT []
CMD ["python", "--version"]
