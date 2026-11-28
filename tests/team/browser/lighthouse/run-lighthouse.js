// Lighthouse 13.6.0 audits (desktop) of the W1/W2 screens, before and after the accessibility fix.
//   ./scripts/browser.ps1 lighthouse            (SQE_A11Y_LABEL=before|after, default before)
// Lighthouse connects to a headless Chromium that is already signed in (remote debugging port), so no session
// cookie is passed on the command line or stored in the reports. Reports: out/browser/lighthouse/<label>/.
import { chromium } from '@playwright/test';
import lighthouse from 'lighthouse';
import fs from 'node:fs';
import path from 'node:path';
import { ACCOUNTS, BASE, OUT } from '../lib/env.js';
import { setUnit, restore, STATE, unit } from '../lib/weblate.js';

const LABEL = process.env.SQE_A11Y_LABEL || 'before';
const dir = path.join(OUT, 'lighthouse', LABEL);
fs.mkdirSync(dir, { recursive: true });
const PORT = 9222;

async function signedIn(username) {
  const profile = fs.mkdtempSync('/tmp/lh-profile-');
  const context = await chromium.launchPersistentContext(profile, { headless: true, args: [`--remote-debugging-port=${PORT}`] });
  const page = context.pages()[0] || await context.newPage();
  if (username) {
    await page.goto(`${BASE}/accounts/login/`);
    await page.fill('input[name=username]', username);
    await page.fill('input[name=password]', ACCOUNTS[`${username.toUpperCase()}_PASSWORD`]);
    await page.click('form input[type=submit][value="Sign in"]');
    await page.waitForURL((url) => !url.pathname.startsWith('/accounts/login/'));
  }
  return context;
}

const screens = [
  { name: 'lh-01-sign-in', user: null, url: async () => '/accounts/login/' },
  { name: 'lh-02-editor-translator', user: 'sqe_translator', url: async () => (await unit('Welcome')).url },
  { name: 'lh-03-editor-reviewer', user: 'sqe_reviewer', setup: () => setUnit('Welcome', 'Bienvenido', STATE.TRANSLATED), url: async () => (await unit('Welcome')).url },
  { name: 'lh-04-translation-overview', user: 'sqe_translator', url: async () => '/projects/sqe-translation-test/sqe-interface-strings/es/' },
];

const summary = {};
for (const screen of screens) {
  await restore();
  if (screen.setup) await screen.setup();
  const context = await signedIn(screen.user);
  const url = BASE + await screen.url();
  const result = await lighthouse(url, {
    port: PORT, output: ['html', 'json'], logLevel: 'error', disableStorageReset: true,
    onlyCategories: ['performance', 'accessibility', 'best-practices', 'seo'],
    formFactor: 'desktop', screenEmulation: { mobile: false, width: 1920, height: 1080, deviceScaleFactor: 1, disabled: false },
    throttlingMethod: 'provided',
  });
  fs.writeFileSync(path.join(dir, `${screen.name}.report.html`), result.report[0]);
  fs.writeFileSync(path.join(dir, `${screen.name}.report.json`), result.report[1]);
  const lhr = result.lhr;
  summary[screen.name] = {
    url: url.replace(BASE, ''), lighthouse: lhr.lighthouseVersion,
    scores: Object.fromEntries(Object.entries(lhr.categories).map(([k, c]) => [k, Math.round(c.score * 100)])),
    failedAccessibilityAudits: lhr.categories.accessibility.auditRefs
      .filter((r) => r.weight > 0 && lhr.audits[r.id].score !== null && lhr.audits[r.id].score < 1)
      .map((r) => ({ id: r.id, title: lhr.audits[r.id].title, items: lhr.audits[r.id].details?.items?.length ?? 0 })),
  };
  console.log(screen.name, JSON.stringify(summary[screen.name].scores));
  await context.close();
}
await restore();
fs.writeFileSync(path.join(dir, 'summary.json'), JSON.stringify(summary, null, 1));
