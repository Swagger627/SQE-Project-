#!/usr/bin/env bash
# SonarQube Community analysis with an enforced quality gate on overall code (GitHub Actions; any Linux Docker host).
#
#   scripts/ci/sonar.sh        needs out/whitebox/coverage.xml from 'scripts/ci/ci.sh whitebox'
#
# 1. Starts a throwaway SonarQube Community server (same pinned image as tests/team/sonar/run_sonar.ps1) on
#    127.0.0.1:9000 of the runner. The default admin password is replaced by a random one that is masked in the log
#    and dies with the runner; an analysis token is generated from it.
# 2. Creates the quality gate "SQE overall code" and assigns it to the project. Every server is new, so every
#    analysis is a first analysis: Sonar way's new-code conditions would never be evaluated (Phase 04). This gate's
#    conditions therefore apply to the overall code. Thresholds and their justification:
#    docs/ci-defects-quality-gates.md section 4.
# 3. Runs the scanner on the 9 pinned modules that hold the W1/W2 functions (tests: tests/team; coverage: the
#    white-box coverage XML), then tests/team/sonar/ci_gate.py waits for the result, resolves only the reviewed
#    false positives and fails unless the gate status is OK.
set -euo pipefail
REPO=$(cd "$(dirname "$0")/../.." && pwd)
SERVER=sonarqube:26.10.0.133078-community@sha256:f95aaa9016dd4e92c7d70691167a6d96dbb5d8acffd61eba1cb4335d364a7840
SCANNER=sonarsource/sonar-scanner-cli:12.4.0.4321_8.4.0@sha256:6e6eca4d552695a98fb7dab84f0c1bd0885ebbfe272654d1552e24bd7f452d51
BASE=http://127.0.0.1:9000
OUT=$REPO/out/sonar-ci
MODULES=auth/permissions.py,trans/validators.py,trans/models/unit.py,trans/models/translation.py,trans/forms.py,api/views.py,api/serializers.py,checks/chars.py,trans/views/edit.py
SOURCES=$(echo "$MODULES" | sed 's#\([^,]*\)#upstream/weblate/weblate/\1#g')
mkdir -p "$OUT"
chmod 777 "$OUT"
test -s "$REPO/out/whitebox/coverage.xml"

docker network inspect sqe-sonar >/dev/null 2>&1 || docker network create sqe-sonar >/dev/null
docker run -d --name sqe-sonarqube --network sqe-sonar -p 127.0.0.1:9000:9000 -e SONAR_ES_BOOTSTRAP_CHECKS_DISABLE=true "$SERVER" >/dev/null
for i in $(seq 120); do
  if curl -sf "$BASE/api/system/status" | grep -q '"status":"UP"'; then break; fi
  if [ "$i" -eq 120 ]; then echo 'SonarQube did not start' >&2; exit 1; fi
  sleep 5
done
echo "SonarQube is up: $(curl -sf "$BASE/api/server/version")"

PASS="$(python3 -c 'import secrets; print(secrets.token_urlsafe(24))')#a1A"
echo "::add-mask::$PASS"
curl -sf -u admin:admin -X POST "$BASE/api/users/change_password" --data-urlencode login=admin \
  --data-urlencode previousPassword=admin --data-urlencode "password=$PASS" >/dev/null
TOKEN=$(curl -sf -u "admin:$PASS" -X POST "$BASE/api/user_tokens/generate" --data-urlencode name=ci \
  | python3 -c 'import json, sys; print(json.load(sys.stdin)["token"])')
echo "::add-mask::$TOKEN"
api() { curl -sf -u "$TOKEN:" -X POST "$BASE/api/$1" "${@:2}" >/dev/null; }

api projects/create --data-urlencode project=sqe-weblate --data-urlencode name=sqe-weblate
api qualitygates/create --data-urlencode 'name=SQE overall code'
# metric, operator, error threshold (ratings: 1 = A, so GT 1 means "worse than A")
while read -r metric op threshold; do
  api qualitygates/create_condition --data-urlencode 'gateName=SQE overall code' --data-urlencode "metric=$metric" \
    --data-urlencode "op=$op" --data-urlencode "error=$threshold"
  echo "gate condition: $metric $op $threshold"
done <<'EOF'
software_quality_reliability_rating GT 1
software_quality_security_rating GT 1
software_quality_maintainability_rating GT 1
security_review_rating GT 1
duplicated_lines_density GT 3
coverage LT 34
EOF
api qualitygates/select --data-urlencode 'gateName=SQE overall code' --data-urlencode projectKey=sqe-weblate
# the gate as the server stores it (SonarQube also adds its default new-code conditions to a new gate)
curl -sf -u "$TOKEN:" "$BASE/api/qualitygates/show?name=SQE%20overall%20code" > "$OUT/gate_definition.json"
python3 -c 'import json, sys; [print("stored gate condition:", c["metric"], c["op"], c["error"]) for c in json.load(open(sys.argv[1]))["conditions"]]' "$OUT/gate_definition.json"

docker run --rm --network sqe-sonar -e SONAR_HOST_URL=http://sqe-sonarqube:9000 -e "SONAR_TOKEN=$TOKEN" \
  -v "$REPO:/work:ro" -v "$OUT:/work/out/sonar-ci" -w /work "$SCANNER" \
  -Dsonar.projectKey=sqe-weblate -Dsonar.projectBaseDir=/work -Dsonar.working.directory=/work/out/sonar-ci/scannerwork \
  -Dsonar.python.version=3.14 -Dsonar.scm.disabled=true "-Dsonar.sources=$SOURCES" -Dsonar.tests=tests/team \
  -Dsonar.exclusions='**/node_modules/**' -Dsonar.test.exclusions='**/node_modules/**' \
  -Dsonar.python.coverage.reportPaths=out/whitebox/coverage.xml

SONAR_TOKEN=$TOKEN python3 "$REPO/tests/team/sonar/ci_gate.py" "$OUT/scannerwork/report-task.txt" "$OUT"
