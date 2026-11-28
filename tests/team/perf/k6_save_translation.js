// NF-K6-01/02 (RC-03, NFR-01): latency of saving a translation, PATCH /api/units/{id}/, as the translator.
// Run with ./scripts/performance.ps1 k6 (docs/performance-recovery.md). Limits set in Phase 02, before measuring:
//   1 user:  p95 <= 500 ms;  5 users: p95 <= 1000 ms;  unexpected failures < 1 %;  >= 60 s at steady state.
// Each virtual user is one editor working on its own string of the SQE fixture (5 strings, so 5 users never write
// the same unit), saving a new text every second (1 s think time, the fastest an editor saves by hand). Only the
// 60 s steady phase after a 10 s warm-up is judged. The token is passed in K6_TOKEN and never printed.
import http from 'k6/http';
import { check, sleep } from 'k6';

const VUS = Number(__ENV.VUS || 1);
const LIMIT = VUS === 1 ? 500 : 1000;
const UNITS = (__ENV.UNIT_IDS || '').split(',').filter(Boolean);
const BASE = __ENV.BASE || 'http://weblate:8080';

export const options = {
  scenarios: {
    warmup: { executor: 'constant-vus', vus: VUS, duration: '10s', gracefulStop: '5s', tags: { phase: 'warmup' } },
    steady: { executor: 'constant-vus', vus: VUS, duration: '60s', startTime: '15s', gracefulStop: '10s', tags: { phase: 'steady' } },
  },
  thresholds: {
    'http_req_duration{phase:steady}': [`p(95)<=${LIMIT}`],
    'http_req_failed{phase:steady}': ['rate<0.01'],
    'checks{phase:steady}': ['rate>=0.99'],
  },
  summaryTrendStats: ['min', 'med', 'avg', 'p(90)', 'p(95)', 'p(99)', 'max'],
};

// only HTTP 200 counts as success; any other status is an unexpected failure
http.setResponseCallback(http.expectedStatuses(200));

export function setup() {
  if (UNITS.length < VUS) throw new Error(`need ${VUS} unit ids, got ${UNITS.length}`);
}

export default function () {
  const id = UNITS[(__VU - 1) % UNITS.length];
  const text = `k6 u${__VU} i${__ITER}`;   // a new text every time (an identical save would be a no-op, FR-05)
  const r = http.patch(`${BASE}/api/units/${id}/`, JSON.stringify({ target: [text], state: 20 }), {
    headers: { Authorization: `Token ${__ENV.K6_TOKEN}`, 'Content-Type': 'application/json', Accept: 'application/json' },
    tags: { name: 'PATCH /api/units/{id}/' },
  });
  check(r, {
    'status 200': (res) => res.status === 200,
    'text saved': (res) => res.status === 200 && res.json('target.0') === text,
  });
  sleep(1);
}
