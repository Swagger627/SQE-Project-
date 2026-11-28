#!/bin/sh
# Mutation run inside the disposable test container (called by: ./scripts/whitebox.ps1 mutate [validators|permissions]).
# /work (the repository) is mounted read-only: Cosmic Ray mutates a copy of the Weblate package in /tmp/mut.
set -e
PY=/app/venv/bin/python
BIN=/app/venv/bin
OUT=/work/out/mutation
SESSIONS=${SQE_MUT_SESSIONS:-validators permissions}
mkdir -p "$OUT" /tmp/mut /tmp/sqe-out
cp -r /work/upstream/weblate/weblate /tmp/mut/weblate
export PYTHONPATH=/tmp/mut:/work/tests/team/mutation
export SQE_OUT=/tmp/sqe-out          # MC/DC row log of the white-box tests goes to /tmp during mutation runs
export SQE_MUT_SRC=/tmp/mut/weblate

echo "== operator self-test"
$PY -m pytest -p no:django -p no:cacheprovider -q tests/team/mutation/test_operators.py
echo "== operators known to Cosmic Ray"
$BIN/cosmic-ray operators | grep -c . | sed 's/^/total operators: /'
$BIN/cosmic-ray operators | grep '^sqe/'

for s in $SESSIONS; do
  cfg=tests/team/mutation/$s.toml
  db=/tmp/$s.sqlite
  echo "== $s: init"
  $BIN/cosmic-ray init "$cfg" "$db" --force
  $BIN/cr-filter-lines --config "$cfg" "$db"
  echo "== $s: baseline (tests must pass on the unmutated copy)"
  $BIN/cosmic-ray baseline "$cfg"
  echo "== $s: exec"
  $BIN/cosmic-ray exec "$cfg" "$db"
  cp "$db" "$OUT/$s.sqlite"
  $BIN/cr-report "$db" --show-pending > "$OUT/$s-report.txt" || true
  $BIN/cr-report "$db" --show-diff --surviving-only > "$OUT/$s-survivors.txt" || true
  $BIN/cosmic-ray dump "$db" > "$OUT/$s-dump.jsonl"
  $BIN/cr-rate "$db" | sed "s/^/$s survival rate: /"
done
# the original package is untouched: compare the copy's unmutated state with the read-only source
diff -r -q /work/upstream/weblate/weblate /tmp/mut/weblate && echo "copy restored after every mutant: identical to upstream"
