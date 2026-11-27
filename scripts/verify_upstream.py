"""Verify that upstream/weblate is an unmodified copy of Weblate at the pinned commit.

    python scripts/verify_upstream.py            # offline: compare every file with upstream/MANIFEST.txt
    python scripts/verify_upstream.py --online   # also re-download GitHub's file list for the commit and
                                                 # check that the manifest matches it
    python scripts/verify_upstream.py --write-manifest <tree.json>   # (re)create the manifest from a
                                                 # GitHub tree listing of the pinned commit

Each file is hashed the way Git hashes blobs (sha1 of "blob <size>\\0" + content), so the hashes can be
compared directly with GitHub's tree listing. Standard library only. Exit code 0 = PASS, 1 = FAIL.
"""

import hashlib
import json
import os
import sys
import urllib.request

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SRC = os.path.join(ROOT, 'upstream', 'weblate')
MANIFEST = os.path.join(ROOT, 'upstream', 'MANIFEST.txt')
REPO, COMMIT = 'WeblateOrg/weblate', '3562388dd005298e3d2c06562987dd3e07be1c89'
EXCLUDED_PREFIXES = ('docs/locales/', 'weblate/locale/')   # see upstream/BASELINE.md


def git_blob_sha(path):
    data = open(path, 'rb').read()
    return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()


def included(entry):
    # regular files only: symbolic links (120000) and the submodule (160000) are excluded
    return entry['type'] == 'blob' and entry['mode'] in ('100644', '100755') and not entry['path'].startswith(EXCLUDED_PREFIXES)


def write_manifest(tree_json):
    tree = json.load(open(tree_json, encoding='utf-8'))
    assert not tree.get('truncated'), 'tree listing truncated'
    rows = sorted((e['path'], e['sha']) for e in tree['tree'] if included(e))
    with open(MANIFEST, 'w', encoding='utf-8', newline='\n') as f:
        f.write(f'# {REPO} @ {COMMIT}: <git blob sha1> <path>; excluded: {", ".join(EXCLUDED_PREFIXES)}, symlinks, submodule\n')
        for path, sha in rows:
            f.write(f'{sha} {path}\n')
    print(f'manifest written: {len(rows)} files')


def read_manifest():
    out = {}
    for line in open(MANIFEST, encoding='utf-8'):
        if line.startswith('#') or not line.strip():
            continue
        sha, path = line.rstrip('\n').split(' ', 1)
        out[path] = sha
    return out


def main(argv):
    if argv[:1] == ['--write-manifest']:
        return write_manifest(argv[1])
    expected = read_manifest()
    actual = {}
    for d, _, files in os.walk(SRC):
        for name in files:
            full = os.path.join(d, name)
            actual[os.path.relpath(full, SRC).replace(os.sep, '/')] = git_blob_sha(full)
    missing = sorted(set(expected) - set(actual))
    extra = sorted(set(actual) - set(expected))
    changed = sorted(p for p in set(expected) & set(actual) if expected[p] != actual[p])
    ok = not (missing or extra or changed)
    print(f'files: manifest {len(expected)}, on disk {len(actual)}; missing {len(missing)}, extra {len(extra)}, modified {len(changed)}')
    for label, items in (('MISSING', missing), ('EXTRA', extra), ('MODIFIED', changed)):
        for p in items[:20]:
            print(f'  {label}: {p}')
    if '--online' in argv:
        url = f'https://api.github.com/repos/{REPO}/git/trees/{COMMIT}?recursive=1'
        req = urllib.request.Request(url, headers={'User-Agent': 'sqe-baseline-check', 'Accept': 'application/vnd.github+json'})
        tree = json.load(urllib.request.urlopen(req, timeout=60))
        online = {e['path']: e['sha'] for e in tree['tree'] if included(e)}
        same = online == expected and not tree.get('truncated')
        print(f'online check against GitHub {REPO}@{COMMIT[:7]}: {"manifest matches" if same else "MANIFEST DIFFERS"} ({len(online)} files)')
        ok &= same
    print('PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]) or 0)
