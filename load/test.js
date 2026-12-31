import http from 'k6/http';
import { check } from 'k6';

export const options = {
  scenarios: { burst: { executor: 'per-vu-iterations', vus: 50, iterations: 1 } },
};

export default function () {
  const res = http.post('http://api:8000/api/generate', null, { headers: {
    Authorization: `Bearer ${__ENV.LOAD_SECRET}-${__VU}`,
    'Idempotency-Key': `${__ENV.RUN}-${__VU}`,
  } });
  check(res, { accepted: (r) => r.status === 202 });
}