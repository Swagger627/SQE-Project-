// Phase 06 role-access checks in the browser (test-design.md §7, RC-01, gate G7). Each test records the decision as
// annotations (role, action, expected, observed); docs/security-testing.md §2 lists them with the API decisions.
import { editor, expect, fillText, openEditor, save, test } from '../lib/fixtures.js';
import { PROJECT, STATE, setUnit, unit } from '../lib/weblate.js';

function record(testInfo, role, action, expected, observed) {
  for (const [type, description] of Object.entries({ role, action, expected, observed })) {
    testInfo.annotations.push({ type, description });
  }
}

test.describe('Security: role-access decisions in the browser', () => {
  test('PW-SEC-01: translator forces an approval (review=30) -> stored as 20, never approved', async ({ rolePage, shot }, testInfo) => {
    await setUnit('Welcome', 'Bienvenido', STATE.TRANSLATED);
    const page = await rolePage('translator');
    await openEditor(page, 'Welcome');
    // the translator has no review radios: the review field is a hidden input. Set it to "Approved" by hand.
    const review = editor.form(page).locator('input[name=review]');
    await expect(review).toHaveAttribute('type', 'hidden');
    await review.evaluate((input) => { input.value = '30'; });
    await fillText(page, 'Bienvenidos');
    await shot(page, 'hidden review field set to 30 by hand');
    await save(page);
    await shot(page, 'after save');
    const after = await unit('Welcome');
    record(testInfo, 'translator', 'approve (forced review=30)', 'deny: not approved', `state ${after.state}, text "${after.text}"`);
    expect(after).toMatchObject({ target: ['Bienvenidos'], state: STATE.TRANSLATED });
  });

  test('PW-SEC-02: translator forces a change of an approved string -> refused, unchanged', async ({ rolePage, shot }, testInfo) => {
    await setUnit('Welcome', 'Bienvenido', STATE.APPROVED);
    const page = await rolePage('translator');
    await openEditor(page, 'Welcome');
    await expect(editor.saveStay(page)).toBeDisabled();
    await fillText(page, 'Cambio forzado');
    await page.evaluate(() => document.querySelectorAll('button[name=save-stay]').forEach((b) => { b.disabled = false; }));
    await save(page);
    const alert = page.locator('.alert-danger').first();
    await expect(alert).toBeVisible();
    await shot(page, 'server refused');
    const after = await unit('Welcome');
    record(testInfo, 'translator', 'change an approved string (forced submit)', 'deny: unchanged',
      `"${(await alert.innerText()).trim().split('\n')[0]}"; state ${after.state}, text "${after.text}"`);
    expect(after).toMatchObject({ target: ['Bienvenido'], state: STATE.APPROVED });
  });

  test('PW-SEC-03: reviewer approves a translated string -> allowed (30)', async ({ rolePage, shot }, testInfo) => {
    await setUnit('Welcome', 'Bienvenido', STATE.TRANSLATED);
    const page = await rolePage('reviewer');
    await openEditor(page, 'Welcome');
    await page.locator(`input[name=review][value="${STATE.APPROVED}"]`).check();
    await save(page);
    await shot(page, 'approved by the reviewer');
    const after = await unit('Welcome');
    record(testInfo, 'reviewer', 'approve', 'allow: state 30', `state ${after.state}`);
    expect(after).toMatchObject({ target: ['Bienvenido'], state: STATE.APPROVED });
  });

  test('PW-SEC-04: anonymous visitor opens the editor URL -> no editor', async ({ rolePage, shot }, testInfo) => {
    await setUnit('Welcome', 'Bienvenido', STATE.TRANSLATED);
    const page = await rolePage('anonymous');
    const response = await page.goto((await unit('Welcome')).url);
    await shot(page, 'anonymous visitor');
    await expect(page.locator('textarea[name=target_0]')).toHaveCount(0);
    record(testInfo, 'anonymous', 'open the editor', 'deny: no editor', `HTTP ${response.status()}, ${page.url().replace(/^https?:\/\/[^/]+/, '')}, editor shown: no`);
    expect([403, 404]).toContain(response.status());
  });

  test('PW-SEC-05: signed-in non-member opens the translation -> 404, no editor', async ({ rolePage, shot }, testInfo) => {
    const page = await rolePage('outsider');
    const response = await page.goto((await unit('Welcome')).url);
    await shot(page, 'non-member');
    await expect(page.locator('textarea[name=target_0]')).toHaveCount(0);
    record(testInfo, 'non-member (sqe_outsider)', 'open the editor', 'deny (404)', `HTTP ${response.status()}, editor shown: no`);
    expect(response.status()).toBe(404);
  });

  for (const role of ['translator', 'reviewer']) {
    test(`PW-SEC-0${role === 'translator' ? 6 : 7}: ${role} opens the project settings -> denied`, async ({ rolePage, shot }, testInfo) => {
      const page = await rolePage(role);
      const response = await page.goto(`/settings/${PROJECT}/`);
      await shot(page, `${role} project settings`);
      await expect(page.locator('input[name=translation_review]')).toHaveCount(0);
      // the settings page answers 404, not 403, to users without the settings permission (trans/views/settings.py
      // L110-111 raise Http404); the API answers the same change with 403 (test-design.md §7)
      record(testInfo, role, 'open project settings', 'deny (404)', `HTTP ${response.status()}, settings form shown: no`);
      expect(response.status()).toBe(404);
    });
  }
});
