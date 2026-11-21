#!/usr/bin/env python3
"""Verify the imported InvenTree baseline against the pinned upstream commit.

Checks every file under upstream/InvenTree/ against upstream/UPSTREAM_MANIFEST.txt
(the complete file list of inventree/InvenTree at commit 67229e4..., with git blob hashes).

Reports and fails (exit code 1) on:
  * ALTERED     - an imported file whose content differs from the upstream blob
  * MISSING     - a file that should have been imported but is absent
  * UNEXPECTED  - a file that is not part of the upstream commit
  * EXCLUDED-PRESENT - a file inside an intentionally excluded path (docs/, src/frontend/)

Notes:
  * Python bytecode caches (__pycache__/, *.pyc) are generated at runtime and ignored.
  * On Windows, Git may check text files out with CRLF line endings. A file is accepted
    if its bytes, or its bytes with CRLF converted to LF, hash to the upstream blob.
  * File permissions (executable bit) are not compared; Windows does not keep them.

Usage:
  python scripts/verify_upstream.py            # offline check against the committed manifest
  python scripts/verify_upstream.py --online   # also confirm the manifest matches GitHub
Only the Python standard library is used.
"""

import hashlib
import json
import os
import sys
import urllib.request

COMMIT = "67229e49308256def6b01806a2ee0cd81f52a7dc"
EXCLUDED_PREFIXES = ("docs/", "src/frontend/")

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASELINE_DIR = os.path.join(REPO_ROOT, "upstream", "InvenTree")
MANIFEST = os.path.join(REPO_ROOT, "upstream", "UPSTREAM_MANIFEST.txt")


def is_excluded(path):
    return path.startswith(EXCLUDED_PREFIXES)


def git_blob_sha(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def load_manifest():
    entries = {}
    with open(MANIFEST, encoding="utf-8") as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            mode, sha, path = line.rstrip("\n").split(" ", 2)
            entries[path] = (mode, sha)
    return entries


def files_on_disk():
    found = set()
    for root, dirs, files in os.walk(BASELINE_DIR):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        for name in files:
            if name.endswith(".pyc"):
                continue
            full = os.path.join(root, name)
            found.add(os.path.relpath(full, BASELINE_DIR).replace(os.sep, "/"))
    return found


def matches(path, expected_sha):
    with open(os.path.join(BASELINE_DIR, path), "rb") as f:
        data = f.read()
    if git_blob_sha(data) == expected_sha:
        return True
    return b"\0" not in data and git_blob_sha(data.replace(b"\r\n", b"\n")) == expected_sha


def check_manifest_online(entries):
    url = f"https://api.github.com/repos/inventree/InvenTree/git/trees/{COMMIT}?recursive=1"
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        tree = json.load(r)
    if tree.get("truncated"):
        print("ONLINE: GitHub returned a truncated tree; cannot compare")
        return False
    remote = {e["path"]: (e["mode"], e["sha"]) for e in tree["tree"] if e["type"] == "blob"}
    if remote == entries:
        print(f"ONLINE: manifest matches GitHub for commit {COMMIT} ({len(remote)} files)")
        return True
    diff = set(remote.items()) ^ set(entries.items())
    print(f"ONLINE: manifest differs from GitHub in {len(diff)} entries")
    return False


def main():
    entries = load_manifest()
    expected = {p for p in entries if not is_excluded(p)}
    excluded = {p for p in entries if is_excluded(p)}
    on_disk = files_on_disk()

    missing = sorted(expected - on_disk)
    extra = sorted(on_disk - expected)
    excluded_present = [p for p in extra if is_excluded(p)]
    unexpected = [p for p in extra if not is_excluded(p)]
    altered = sorted(p for p in expected & on_disk if not matches(p, entries[p][1]))

    for label, items in (("ALTERED", altered), ("MISSING", missing),
                         ("UNEXPECTED", unexpected), ("EXCLUDED-PRESENT", excluded_present)):
        for p in items:
            print(f"{label}: {p}")

    ok = not (altered or missing or unexpected or excluded_present)
    if "--online" in sys.argv[1:]:
        ok = check_manifest_online(entries) and ok

    print(f"\nUpstream commit:            {COMMIT}")
    print(f"Files in upstream commit:   {len(entries)}")
    print(f"Intentionally excluded:     {len(excluded)} (under {', '.join(EXCLUDED_PREFIXES)})")
    print(f"Expected imported files:    {len(expected)}")
    print(f"Verified unchanged:         {len(expected & on_disk) - len(altered)}")
    print(f"Altered / missing / unexpected / excluded-present: "
          f"{len(altered)} / {len(missing)} / {len(unexpected)} / {len(excluded_present)}")
    print("RESULT: PASS" if ok else "RESULT: FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
