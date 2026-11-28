#!/bin/sh
# One Cosmic Ray HTTP worker (./scripts/whitebox.ps1 mutate -Workers N). Each worker has its own disposable copy of the
# Weblate package and its own test database, so mutants never share files or data.
set -e
mkdir -p /tmp/mut /tmp/sqe-out
cp -r /work/upstream/weblate/weblate /tmp/mut/weblate
export PYTHONPATH=/tmp/mut:/work/tests/team/mutation SQE_OUT=/tmp/sqe-out SQE_MUT_SRC=/tmp/mut/weblate
exec /app/venv/bin/cosmic-ray --verbosity WARNING http-worker --port 9876
