// Signs in each role once through Weblate's real login form and keeps the session as a Playwright storage state in
// the container's /tmp. Passwords are typed here only, outside the test report (no trace, no video, no screenshot).
import { chromium } from '@playwright/test';
import fs from 'node:fs';
import { ACCOUNTS, AUTH_DIR, BASE, DESKTOP, ROLES } from './env.js';
import { restore } from './weblate.js';

export default async function globalSetup() {
  fs.mkdirSync(AUTH_DIR, { recursive: true });
  // headless: the sign-in form (with the password) is never shown on screen or captured
  const browser = await chromium.launch(DESKTOP ? { channel: 'msedge', headless: true } : { headless: true });
  for (const [role, username] of Object.entries(ROLES)) {
    const context = await browser.newContext();
    const page = await context.newPage();
    await page.goto(`${BASE}/accounts/login/`);
    await page.fill('input[name=username]', username);
    await page.fill('input[name=password]', ACCOUNTS[`${username.toUpperCase()}_PASSWORD`]);
    await page.click('form input[type=submit][value="Sign in"]');
    await page.waitForURL((url) => !url.pathname.startsWith('/accounts/login/'));
    await context.storageState({ path: `${AUTH_DIR}/${role}.json` });
    await context.close();
  }
  await browser.close();
  await restore();
}
