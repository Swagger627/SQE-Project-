// Weblate REST API helpers for set-up and read-back (admin token from the git-ignored accounts file).
// The tests act through the browser; the API is used only to arrange start states and to check postconditions.
import { ACCOUNTS, BASE } from './env.js';

export const PROJECT = 'sqe-translation-test';
export const TRANSLATION = `/api/translations/${PROJECT}/sqe-interface-strings/es/`;
export const N = 20;          // max-length check limit (flag on every string)
export const H = 10 * (N + 100); // hard limit, 1200
export const STATE = { EMPTY: 0, NEEDS_EDITING: 10, NEEDS_REWRITING: 11, TRANSLATED: 20, APPROVED: 30 };

async function api(method, path, body) {
  const response = await fetch(BASE + path, {
    method,
    headers: { Authorization: `Token ${ACCOUNTS.ADMIN_TOKEN}`, 'Content-Type': 'application/json' },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const text = await response.text();
  if (!response.ok) throw new Error(`${method} ${path} -> ${response.status}: ${text.slice(0, 300)}`);
  return text ? JSON.parse(text) : null;
}

export async function units() {
  const data = await api('GET', `${TRANSLATION}units/?page_size=50`);
  return Object.fromEntries(data.results.map((u) => [u.source[0], u]));
}

export async function unit(source) {
  const u = (await units())[source];
  if (!u) throw new Error(`no unit ${source}`);
  return { id: u.id, target: u.target, text: u.target.join(''), state: u.state, url: u.web_url.replace(/^https?:\/\/[^/]+/, '') };
}

/** Put a unit into a start state as admin (arrangement only; the admin may also approve). */
export async function setUnit(source, text, state) {
  const u = await unit(source);
  await api('PATCH', `/api/units/${u.id}/`, { target: [text], state });
}

export async function setReview(on) {
  await api('PATCH', `/api/projects/${PROJECT}/`, { translation_review: on });
}

export async function changeCount() {
  return (await api('GET', `${TRANSLATION}changes/?page_size=1`)).count;
}

/** Baseline of the SQE fixture: review on, every string untranslated (state 0, empty). */
export async function restore() {
  await setReview(true);
  for (const u of Object.values(await units())) {
    if (u.state !== 0 || u.target.some(Boolean)) {
      await api('PATCH', `/api/units/${u.id}/`, { target: [''], state: 0 });
    }
  }
}
