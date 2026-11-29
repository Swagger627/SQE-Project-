#!/bin/sh
# One CI mutation shard inside the test container (called by scripts/ci/ci.sh mutation <session> <shard> <shards>).
# Same steps as run_mutation.sh for one session, plus shard.py; the results go to out/mutation-ci/ for the gate
# (tests/team/mutation/mutation_gate.py). /work (the repository) is mounted read-only; Cosmic Ray mutates a copy.
set -eu
s=$1
shard=$2
shards=$3
PY=/app/venv/bin/python
BIN=/app/venv/bin
OUT=/work/out/mutation-ci
mkdir -p "$OUT" /tmp/mut /tmp/sqe-out
cp -r /work/upstream/weblate/weblate /tmp/mut/weblate
export PYTHONPATH=/tmp/mut:/work/tests/team/mutation
export SQE_OUT=/tmp/sqe-out
export SQE_MUT_SRC=/tmp/mut/weblate
cfg=tests/team/mutation/$s.toml
db=/tmp/$s-$shard.sqlite

echo "== operator self-test"
$PY -m pytest -p no:django -p no:cacheprovider -q tests/team/mutation/test_operators.py
echo "== $s shard $shard/$shards: init"
$BIN/cosmic-ray init "$cfg" "$db" --force
$BIN/cr-filter-lines --config "$cfg" "$db"
$PY tests/team/mutation/shard.py "$db" "$shard" "$shards"
echo "== $s: baseline (the tests must pass on the unmutated copy)"
$BIN/cosmic-ray baseline "$cfg"
echo "== $s shard $shard: exec"
$BIN/cosmic-ray exec "$cfg" "$db"
cp "$db" "$OUT/$s-$shard.sqlite"
$BIN/cr-rate "$db" | sed "s/^/$s shard $shard survival rate: /"
# the copy is back to the pinned source after every mutant
diff -r -q /work/upstream/weblate/weblate /tmp/mut/weblate
echo "copy restored after every mutant: identical to upstream"
