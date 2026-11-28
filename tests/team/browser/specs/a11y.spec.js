// Accessibility audit (axe-core 4.14.0, WCAG 2.0/2.1 A and AA rules) of the screens used by W1/W2.
// Every result is saved as JSON (out/browser/axe/<screen>.json) and summarised in out/browser/axe/summary.json; the
// test fails only if axe cannot run. The findings are analysed in docs/browser-testing.md (before/after one fix).
import AxeBuilder from '@axe-core/playwright';
import fs from 'node:fs';
import path from 'node:path';
import { expect, fillText, openEditor, save, test } from '../lib/fixtures.js';
import { OUT } from '../lib/env.js';
import { H, STATE, setUnit, unit } from '../lib/weblate.js';

const TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'];
const LABEL = process.env.SQE_A11Y_LABEL || 'before';   // 'before' or 'after' the accessibility fix
const dir = path.join(OUT, 'axe', LABEL);

async function audit(page, name, shot) {
  const result = await new AxeBuilder({ page }).withTags(TAGS).analyze();
  fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(path.join(dir, `${name}.json`), JSON.stringify(result, null, 1));
  const summary = {
    screen: name, url: page.url().replace(/^https?:\/\/[^/]+/, ''), axe: result.testEngine.version,
    violations: result.violations.map((v) => ({ id: v.id, impact: v.impact, nodes: v.nodes.length, help: v.help, wcag: v.tags.filter((t) => t.startsWith('wcag')) })),
    passes: result.passes.length, incomplete: result.incomplete.length,
  };
  const file = path.join(dir, 'summary.json');
  const all = fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, 'utf8')) : {};
  all[name] = summary;
  fs.writeFileSync(file, JSON.stringify(all, null, 1));
  await shot(page, `${name} audited`);
  expect(result.testEngine.name).toBe('axe-core');
  return summary;
}

test.describe(`Accessibility (axe-core, ${LABEL})`, () => {
  test('A11Y-01 sign-in page (anonymous)', async ({ rolePage, shot }) => {
    const page = await rolePage('anonymous');
    await page.goto('/accounts/login/');
    await audit(page, 'a11y-01-sign-in', shot);
  });

  test('A11Y-02 translation overview (translator)', async ({ rolePage, shot }) => {
    const page = await rolePage('translator');
    await page.goto('/projects/sqe-translation-test/sqe-interface-strings/es/');
    await audit(page, 'a11y-02-translation-overview', shot);
  });

  test('A11Y-03 editor, translator (W1)', async ({ rolePage, shot }) => {
    const page = await rolePage('translator');
    await openEditor(page, 'Welcome');
    await audit(page, 'a11y-03-editor-translator', shot);
  });

  test('A11Y-04 editor with the "too long" error (W1, UC-06 E1)', async ({ rolePage, shot }) => {
    const page = await rolePage('translator');
    await openEditor(page, 'Welcome');
    await fillText(page, 'x'.repeat(H + 1));
    await save(page);
    await expect(page.getByText('Translation text too long!').first()).toBeVisible();
    await audit(page, 'a11y-04-editor-error', shot);
    expect(await unit('Welcome')).toMatchObject({ state: STATE.EMPTY });
  });

  test('A11Y-05 editor, reviewer with review choices (W2)', async ({ rolePage, shot }) => {
    await setUnit('Welcome', 'Bienvenido', STATE.TRANSLATED);
    const page = await rolePage('reviewer');
    await openEditor(page, 'Welcome');
    await audit(page, 'a11y-05-editor-reviewer', shot);
  });

  test('A11Y-06 editor, translator on an approved string (BR-03 notice)', async ({ rolePage, shot }) => {
    await setUnit('Welcome', 'Bienvenido', STATE.APPROVED);
    const page = await rolePage('translator');
    await openEditor(page, 'Welcome');
    await audit(page, 'a11y-06-editor-approved-notice', shot);
  });
});
