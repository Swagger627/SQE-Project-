// UC-05 Try to change an approved string (translator). docs/use-cases.md
import { editor, expect, fillText, openEditor, save, test } from '../lib/fixtures.js';
import { STATE, setReview, setUnit, unit } from '../lib/weblate.js';

test.describe('UC-05 Try to change an approved string', () => {
  test.beforeEach(async () => { await setUnit('Welcome', 'Bienvenido', STATE.APPROVED); });

  test('main: translator sees the restriction and cannot save', async ({ rolePage, shot }) => {
    const page = await rolePage('translator');
    await openEditor(page, 'Welcome');
    await expect(editor.saveStay(page)).toBeDisabled();
    await expect(editor.saveContinue(page)).toBeDisabled();
    await expect(page.getByText('Only reviewers can change approved strings. Please add a suggestion if you think the string should be changed.')).toBeVisible();
    await expect(page.locator('input[name=review][value="30"]')).toBeDisabled();
    await shot(page, 'restriction shown, save disabled');
    expect(await unit('Welcome')).toMatchObject({ target: ['Bienvenido'], state: STATE.APPROVED });
  });

  test('A1: a reviewer edits the same approved string -> allowed', async ({ rolePage, shot }) => {
    const page = await rolePage('reviewer');
    await openEditor(page, 'Welcome');
    await expect(editor.saveStay(page)).toBeEnabled();
    await fillText(page, 'Bienvenida');
    await page.locator('input[name=review][value="30"]').check();
    await save(page);
    await shot(page, 'reviewer saved the change');
    expect(await unit('Welcome')).toMatchObject({ target: ['Bienvenida'], state: STATE.APPROVED });
  });

  test('A2: with review turned off the translator may edit it', async ({ rolePage, shot }) => {
    await setReview(false);
    const page = await rolePage('translator');
    await openEditor(page, 'Welcome');
    await expect(editor.saveStay(page)).toBeEnabled();
    await fillText(page, 'Bienvenida');
    await save(page);
    await shot(page, 'translator saved with review off');
    expect(await unit('Welcome')).toMatchObject({ target: ['Bienvenida'], state: STATE.TRANSLATED });
  });

  test('E1: a forced POST from the translator is refused by the server, string unchanged', async ({ rolePage, shot }, testInfo) => {
    const page = await rolePage('translator');
    await openEditor(page, 'Welcome');
    await fillText(page, 'Cambio forzado');
    // what a user could do with the browser's developer tools: re-enable the disabled button and submit
    await page.evaluate(() => document.querySelectorAll('button[name=save-stay]').forEach((b) => { b.disabled = false; }));
    await shot(page, 'save button re-enabled by hand');
    await save(page);
    const alert = page.locator('.alert-danger').first();
    await expect(alert).toBeVisible();
    testInfo.annotations.push({ type: 'message', description: (await alert.innerText()).trim() });
    await shot(page, 'server refused');
    expect(await unit('Welcome')).toMatchObject({ target: ['Bienvenido'], state: STATE.APPROVED });
  });

  test('E2: an anonymous visitor gets no editor', async ({ rolePage, shot }) => {
    const page = await rolePage('anonymous');
    const u = await unit('Welcome');
    const response = await page.goto(u.url);
    await shot(page, 'anonymous visitor');
    await expect(page.locator('textarea[name=target_0]')).toHaveCount(0);
    expect([302, 403, 404]).toContain(response.status() === 200 && page.url().includes('/accounts/login/') ? 302 : response.status());
    expect(await unit('Welcome')).toMatchObject({ target: ['Bienvenido'], state: STATE.APPROVED });
  });
});
