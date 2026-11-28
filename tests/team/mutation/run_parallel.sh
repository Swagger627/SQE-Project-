#!/bin/sh
# Executes a mutation session on HTTP workers (called by ./scripts/whitebox.ps1 mutate -Workers N).
# SQE_MUT_SURVIVORS_OF=<file>: only the survivors of that earlier session (run 2). Otherwise continues
# out/mutation/<session>-partial.sqlite when it exists (pending mutants only), or starts a new session.
# SQE_MUT_SUFFIX is appended to the result file names.
set -e
BIN=/app/venv/bin
OUT=/work/out/mutation
s=$SQE_MUT_SESSIONS
cfg=/tmp/$s.toml
db=/tmp/$s.sqlite
# `cosmic-ray init` reads the module at its configured path, so this container needs the copy too
mkdir -p /tmp/mut && cp -r /work/upstream/weblate/weblate /tmp/mut/weblate
export PYTHONPATH=/tmp/mut:/work/tests/team/mutation   # the custom operators (provider "sqe") must be loadable here as well
sed '/^\[cosmic-ray.distributor\]/,/^name = "local"/d' tests/team/mutation/$s.toml > "$cfg"
printf '\n[cosmic-ray.distributor]\nname = "http"\n\n[cosmic-ray.distributor.http]\nworker-urls = [%s]\n' "$SQE_WORKER_URLS" >> "$cfg"
if [ -n "$SQE_MUT_SURVIVORS_OF" ]; then
  # run 2: only the mutants that survived the given earlier session (tests/team/mutation/only_survivors.py)
  $BIN/cosmic-ray init "$cfg" "$db" --force
  /app/venv/bin/python tests/team/mutation/only_survivors.py "$OUT/$SQE_MUT_SURVIVORS_OF" "$db"
  echo "== $s: survivors of $SQE_MUT_SURVIVORS_OF only"
elif [ -f "$OUT/$s-partial.sqlite" ]; then
  cp "$OUT/$s-partial.sqlite" "$db"
  echo "== $s: continuing the saved partial session"
else
  $BIN/cosmic-ray init "$cfg" "$db" --force
  $BIN/cr-filter-lines --config "$cfg" "$db"
fi
echo "== $s: exec on workers: $SQE_WORKER_URLS"
$BIN/cosmic-ray exec "$cfg" "$db"
cp "$db" "$OUT/$s$SQE_MUT_SUFFIX.sqlite"
$BIN/cr-report "$db" --show-pending > "$OUT/$s$SQE_MUT_SUFFIX-report.txt" || true
$BIN/cr-report "$db" --show-diff --surviving-only > "$OUT/$s$SQE_MUT_SUFFIX-survivors.txt" || true
$BIN/cosmic-ray dump "$db" > "$OUT/$s$SQE_MUT_SUFFIX-dump.jsonl"
$BIN/cr-rate "$db" | sed "s/^/$s survival rate: /"
