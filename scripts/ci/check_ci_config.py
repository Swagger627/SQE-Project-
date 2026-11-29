"""Configuration integrity checks for the CI pipeline (standard library only).

    python scripts/ci/check_ci_config.py

Fails (exit code 1) when:
  1. a workflow or a script the pipeline runs contains an escape hatch that can turn a failure into a success:
     `continue-on-error`, `|| true`, `|| :`, `|| exit 0` or `set +e`;
  2. a GitHub Action is not pinned to a full commit SHA;
  3. a container image used by the pipeline, the stack or the test images is not pinned by sha256 digest;
  4. the workflow does not run on pull requests to main.
"""

import glob
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
HATCHES = [r'continue-on-error', r'\|\|\s*true\b', r'\|\|\s*:(\s|$)', r'\|\|\s*exit\s+0\b', r'\bset\s+\+e\b']
# every file the workflow executes (shell scripts, Python gates, test-container scripts)
PIPELINE = ['.github/workflows/*.yml', 'scripts/ci/*.sh', 'scripts/ci/*.py', 'tests/team/mutation/run_shard.sh', 'tests/team/whitebox/run_patched.sh',
            'tests/team/mutation/shard.py', 'tests/team/mutation/mutation_gate.py', 'tests/team/sonar/ci_gate.py',
            'tests/team/whitebox/function_coverage.py']
IMAGES = ['.github/workflows/*.yml', 'scripts/ci/*.sh', 'deploy/weblate/docker-compose.yml', 'docker/*/Dockerfile',
          'scripts/*.ps1', 'tests/team/sonar/run_sonar.ps1']
problems = []


def files(patterns):
    for p in patterns:
        yield from sorted(glob.glob(os.path.join(ROOT, p)))


def rel(path):
    return os.path.relpath(path, ROOT).replace('\\', '/')


for path in files(PIPELINE):
    if os.path.abspath(path) == os.path.abspath(__file__):
        continue  # this file names the patterns it looks for
    for n, line in enumerate(open(path, encoding='utf-8'), 1):
        code = line.split('#', 1)[0] if path.endswith(('.sh', '.yml')) else line
        for pattern in HATCHES:
            if re.search(pattern, code):
                problems.append(f'{rel(path)}:{n}: escape hatch {pattern!r}: {line.strip()}')

workflows = list(files(['.github/workflows/*.yml']))
if not workflows:
    problems.append('no workflow in .github/workflows')
for path in workflows:
    text = open(path, encoding='utf-8').read()
    for n, line in enumerate(text.splitlines(), 1):
        m = re.search(r'uses:\s*([^\s#]+)', line)
        if m and not re.fullmatch(r'[\w.-]+/[\w./-]+@[0-9a-f]{40}', m.group(1)):
            problems.append(f'{rel(path)}:{n}: action not pinned to a commit SHA: {m.group(1)}')
    if not re.search(r'pull_request:\s*\n\s+branches:\s*\[\s*main\s*\]', text):
        problems.append(f'{rel(path)}: does not run on pull requests to main')

for path in files(IMAGES):
    for n, line in enumerate(open(path, encoding='utf-8'), 1):
        for ref in re.findall(r'(?:image:\s*|FROM\s+|=\s*[\'"]?)((?:[\w.-]+/)*(?:postgres|valkey|weblate|sonarqube|sonar-scanner-cli|playwright|zap-stable|k6|python)(?::v?\d[\w.-]*)?(?:@sha256:[0-9a-f]{64})?)(?![\w:])', line):
            if '@sha256:' not in ref and ':' in ref and not ref.startswith('sqe-'):
                problems.append(f'{rel(path)}:{n}: image not pinned by digest: {ref}')

print(f'checked {len(list(files(PIPELINE)))} pipeline files, {len(workflows)} workflow(s), images in {len(list(files(IMAGES)))} files')
print('\n'.join(problems) if problems else 'CI CONFIGURATION CHECKS PASS (no escape hatches, actions pinned to SHAs, images pinned by digest)')
sys.exit(1 if problems else 0)
