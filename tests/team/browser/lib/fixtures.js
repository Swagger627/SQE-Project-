// Test fixtures: a signed-in page per role, the fixture restored before every test, and evidence screenshots.
import { test as base, expect } from '@playwright/test';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { AUTH_DIR, DESKTOP, OUT } from './env.js';
import { restore, unit } from './weblate.js';

const CAPTURE = path.resolve(process.env.SQE_REPO || '/work/repo', 'scripts', 'capture-screen.ps1');

function slug(text) {
  return text.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 60);
}

export const test = base.extend({
  // restore the SQE fixture to its baseline before every test, whatever the previous test left
  fixtureReset: [async ({}, use) => { await restore(); await use(); }, { auto: true }],

  rolePage: async ({ browser }, use) => {
    const contexts = [];
    await use(async (role) => {
      const context = await browser.newContext(role === 'anonymous' ? {} : { storageState: `${AUTH_DIR}/${role}.json` });
      contexts.push(context);
      return context.newPage();
    });
    for (const c of contexts) await c.close();
  },

  // shot(page, 'name'): a full-screen 1920x1080 capture of the virtual display (the real browser window, with its
  // address bar), numbered in test order and attached to the report. Nothing is edited after capture.
  shot: async ({}, use, testInfo) => {
    let n = 0;
    const dir = path.join(OUT, 'screenshots', path.basename(testInfo.file, '.spec.js'), slug(testInfo.title));
    fs.mkdirSync(dir, { recursive: true });
    await use(async (page, name) => {
      n += 1;
      const file = path.join(dir, `${String(n).padStart(2, '0')}-${slug(name)}.png`);
      await assertUntouched(page);
      await page.bringToFront();
      await page.waitForLoadState('networkidle');
      await page.waitForTimeout(400);                   // let the window finish painting
      if (DESKTOP) {
        // the whole Windows screen; refused unless this test's Edge window is in the foreground
        const title = (await page.title()).slice(0, 25);
        execFileSync('powershell', ['-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', CAPTURE, '-Path', file, '-Title', title]);
        await assertUntouched(page);  // nothing was typed while the screen was captured
      } else {
        execFileSync('scrot', ['--overwrite', file]);
      }
      await testInfo.attach(name, { path: file, contentType: 'image/png' });
    });
  },
});

export { expect };

// Text the test put into the editor, per page. shot() refuses to capture if the text box holds anything else, so a
// screenshot can never show input that the test did not make (for example keystrokes from someone at the laptop).
const entered = new WeakMap();

/** Fill the editor's text box and remember the value for the screenshot check. */
export async function fillText(page, text) {
  await page.locator('textarea[name=target_0]').fill(text);
  await expect(page.locator('textarea[name=target_0]')).toHaveValue(text);
  entered.set(page, text);
}

/** Record text typed with the keyboard (UC-06 A2) for the same check. */
export function expectEntered(page, text) { entered.set(page, text); }

/** After a save made without the save() helper (keyboard shortcut), the entered text no longer applies. */
export function savedByKeyboard(page) { entered.delete(page); }

async function assertUntouched(page) {
  if (!entered.has(page)) return;
  const value = await page.locator('textarea[name=target_0]').inputValue();
  if (value !== entered.get(page)) {
    throw new Error(`text box changed outside the test (${value.length} characters instead of ${entered.get(page).length})`);
  }
}

/** Click a save button. The entered text no longer applies afterwards: the API read-back checks the result. */
export async function save(page, which = 'stay') {
  entered.delete(page);
  await page.locator(which === 'continue' ? 'button[name=save]' : 'button[name=save-stay]').click();
  await page.waitForLoadState('networkidle');
}

/** Open the editor of a string (by source text) in the given page. */
export async function openEditor(page, source) {
  const u = await unit(source);
  await page.goto(u.url);
  await expect(page.locator('textarea[name=target_0]')).toBeVisible();
  return u;
}

export const editor = {
  text: (page) => page.locator('textarea[name=target_0]'),
  form: (page) => page.locator('form', { has: page.locator('textarea[name=target_0]') }),
  checksum: (page) => page.locator('form', { has: page.locator('textarea[name=target_0]') }).locator('input[name=checksum]'),
  needsEditing: (page) => page.locator('input[name=fuzzy][type=checkbox]'),
  saveStay: (page) => page.locator('button[name=save-stay]'),
  saveContinue: (page) => page.locator('button[name=save]'),
  review: (page, label) => page.locator('.review_radio label', { hasText: label }),
  messages: (page) => page.locator('.alert'),
};
