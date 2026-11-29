#!/bin/sh
# "Patched application" inside the test container (scripts/ci/ci.sh patched; ./scripts/whitebox.ps1 patched).
#
# The application under test is the pinned Weblate release plus the team's reviewed fixes in patches/weblate/*.patch.
# /work (the repository, including upstream/weblate) is mounted read-only: the patches are applied to a copy in
# /tmp/app, so the pinned source stays byte-identical (scripts/verify_upstream.py). Then:
#   1. all white-box tests with SQE_APPLICATION=patched (tests of a fixed defect expect the fixed behaviour);
#   2. Weblate's own tests of the code the patches touch (string editing, read-only and protected states, source
#      strings, unit flags, the Fill read-only add-on), so a fix cannot break upstream-tested behaviour.
set -eu
PY=/app/venv/bin/python
OUT=/work/out/patched
mkdir -p "$OUT"
rm -rf /tmp/app
mkdir -p /tmp/app
cp -r /work/upstream/weblate/weblate /tmp/app/weblate
cp /work/upstream/weblate/pyproject.toml /tmp/app/pyproject.toml
count=0
for p in /work/patches/weblate/*.patch; do
  [ -e "$p" ] || break
  echo "== applying $(basename "$p")"
  (cd /tmp/app && git apply --verbose --whitespace=nowarn "$p")
  count=$((count + 1))
done
echo "patches applied: $count"
if diff -ru /work/upstream/weblate/weblate /tmp/app/weblate > "$OUT/application.diff"; then
  echo "the patched application is identical to the pinned release"
else
  echo "== difference between the pinned release and the application under test"
  cat "$OUT/application.diff"
fi

export PYTHONPATH=/tmp/app SQE_APPLICATION=patched
echo "== 1. white-box tests (SQE_APPLICATION=patched)"
$PY -m pytest -c tests/team/whitebox/pytest.ini -p no:cacheprovider -rA --junitxml="$OUT/junit_whitebox.xml" tests/team/whitebox
echo "== 2. Weblate's own tests of the patched code"
cd /tmp/app
$PY -m pytest -p no:cacheprovider --no-cov -q -n 4 --junitxml="$OUT/junit_weblate.xml" \
  weblate/trans/tests/test_edit.py weblate/trans/tests/test_source_edit.py weblate/trans/tests/test_protected_states.py \
  weblate/trans/tests/test_unit_flags.py weblate/trans/tests/test_unit_state_locks.py weblate/trans/tests/test_models.py \
  "weblate/addons/tests.py::GettextAddonTest::test_read_only" \
  "weblate/addons/tests.py::GettextAddonTest::test_read_only_daily_reuses_prefetched_units"
