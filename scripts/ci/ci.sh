#!/usr/bin/env bash
# Linux counterpart of scripts/whitebox.ps1 for GitHub Actions (also runs on any Linux host with Docker).
#
#   scripts/ci/ci.sh image                              build the pinned test image (docker/test/Dockerfile)
#   scripts/ci/ci.sh whitebox                           white-box tests + coverage, then the 22-function coverage gate
#   scripts/ci/ci.sh mutation <session> <shard> <n>     one shard of the Cosmic Ray session (validators | permissions)
#   scripts/ci/ci.sh patched                            the patched application: pinned Weblate + patches/weblate/*.patch
#                                                       (tests/team/whitebox/run_patched.sh)
#
# Same isolation as on the laptop: a throwaway PostgreSQL container on an internal network, the repository mounted
# read-only, only out/ writable, Weblate's test data in CI_BASE_DIR inside the container. A failing test, a failing
# gate or a failing command stops the script with a non-zero exit code (set -euo pipefail; no error is ignored).
set -euo pipefail
REPO=$(cd "$(dirname "$0")/../.." && pwd)
IMAGE=sqe-weblate-test:2026.11.2
POSTGRES=postgres:18-alpine@sha256:0115267ab5a509022df9319c77be365cef335adb71556c75f60f5360ee247e71

start_db() {
  docker network inspect sqe-unit >/dev/null 2>&1 || docker network create --internal sqe-unit >/dev/null
  if [ -z "$(docker ps -q --filter name=^sqe-unit-db$)" ]; then
    # trust auth is safe here: the network is internal and the database holds only generated test data
    docker run -d --name sqe-unit-db --network sqe-unit --tmpfs /var/lib/postgresql:rw \
      -e POSTGRES_USER=weblate -e POSTGRES_DB=weblate -e POSTGRES_HOST_AUTH_METHOD=trust "$POSTGRES" >/dev/null
  fi
  for _ in $(seq 60); do
    if docker exec sqe-unit-db pg_isready -U weblate -h 127.0.0.1 >/dev/null 2>&1; then return 0; fi
    sleep 1
  done
  echo 'test database did not start' >&2
  return 1
}

in_test_image() {  # in_test_image <shell command> [extra docker run arguments...]
  local cmd=$1
  shift
  start_db
  docker run --rm --network sqe-unit -v "$REPO:/work:ro" -v "$REPO/out:/work/out" -w /work \
    -e CI_DB_HOST=sqe-unit-db -e CI_DB_USER=weblate -e CI_DB_NAME=weblate -e CI_BASE_DIR=/tmp/sqe-unit \
    -e DJANGO_SETTINGS_MODULE=weblate.settings_test -e PYTHONPATH=/work/upstream/weblate -e PYTHONDONTWRITEBYTECODE=1 \
    -e COVERAGE_FILE=/work/out/whitebox/.coverage "$@" "$IMAGE" sh -c "$cmd"
}

# the container user (weblate) must be able to write the results
mkdir -p "$REPO/out/whitebox" "$REPO/out/mutation-ci" "$REPO/out/patched"
chmod 777 "$REPO/out" "$REPO/out/whitebox" "$REPO/out/mutation-ci" "$REPO/out/patched"

case "${1:-}" in
  image)
    docker build -t "$IMAGE" "$REPO/docker/test"
    ;;
  whitebox)
    # identical to './scripts/whitebox.ps1 test', followed by the coverage gate (--gate)
    modules='*/auth/permissions.py,*/trans/validators.py,*/trans/models/unit.py,*/trans/models/translation.py,*/trans/forms.py,*/api/views.py,*/api/serializers.py,*/checks/chars.py,*/trans/views/edit.py'
    cov='/app/venv/bin/python -m coverage'
    rc='--rcfile=tests/team/whitebox/coveragerc'
    in_test_image "/app/venv/bin/python -m pytest -c tests/team/whitebox/pytest.ini -p no:cacheprovider -rA \
--junitxml=out/whitebox/junit.xml --cov --cov-config=tests/team/whitebox/coveragerc --cov-branch --cov-report= tests/team/whitebox; status=\$?; \
$cov report -m $rc --include='$modules'; $cov html $rc --include='$modules' -d out/whitebox/html --quiet; \
$cov xml $rc -o out/whitebox/coverage.xml --quiet; $cov json $rc -o out/whitebox/coverage.json --quiet; \
[ \$status -eq 0 ] || { echo \"WHITE-BOX TESTS FAILED (pytest exit \$status)\"; exit \$status; }; \
/app/venv/bin/python tests/team/whitebox/function_coverage.py out/whitebox/coverage.json out/whitebox/function_coverage.md --gate"
    ;;
  mutation)
    session=$2 shard=$3 shards=$4
    in_test_image "sh tests/team/mutation/run_shard.sh $session $shard $shards" -e "CI_DB_NAME=weblate_mut_${session}_$shard"
    ;;
  patched)
    in_test_image "sh tests/team/whitebox/run_patched.sh" -e CI_DB_NAME=weblate_patched -e PYTHONPATH=/tmp/app
    ;;
  *)
    echo "usage: $0 image | whitebox | mutation <session> <shard> <shards> | patched" >&2
    exit 2
    ;;
esac
