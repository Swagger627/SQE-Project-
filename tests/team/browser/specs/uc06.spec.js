// UC-06 Save an over-length translation and correct it (translator). The assignment's usability task: a rejected
// value, an error that explains the fix, then success. docs/use-cases.md
import { editor, expect, expectEntered, fillText, openEditor, save, savedByKeyboard, test } from '../lib/fixtures.js';
import { H, N, STATE, unit } from '../lib/weblate.js';

test.describe('UC-06 Save an over-length translation and correct it', () => {
  test('main: 21 characters are saved as Needs rewriting, then corrected to 20 -> Translated', async ({ rolePage, shot }) => {
    const page = await rolePage('translator');
    await openEditor(page, 'Welcome');
    await fillText(page, 'x'.repeat(N + 1));
    await shot(page, '21 characters, counter over the limit');
    await save(page);
    await expect(page.getByText('Maximum length of translation').first()).toBeVisible();
    await shot(page, 'saved as needs rewriting with the check');
    expect(await unit('Welcome')).toMatchObject({ state: STATE.NEEDS_REWRITING });
    await fillText(page, 'x'.repeat(N));
    await editor.needsEditing(page).uncheck().catch(() => {});
    await save(page);
    await shot(page, 'corrected to 20 characters');
    expect(await unit('Welcome')).toMatchObject({ target: ['x'.repeat(N)], state: STATE.TRANSLATED });
  });

  test('A1: exactly 20 characters are saved as Translated (20)', async ({ rolePage, shot }) => {
    const page = await rolePage('translator');
    await openEditor(page, 'Welcome');
    await fillText(page, 'x'.repeat(N));
    await save(page);
    await shot(page, 'after save');
    expect(await unit('Welcome')).toMatchObject({ target: ['x'.repeat(N)], state: STATE.TRANSLATED });
  });

  test('A2: keyboard only: focus the text box, type, save with Ctrl+Enter', async ({ rolePage, shot }) => {
    const page = await rolePage('translator');
    await openEditor(page, 'Welcome');
    // no mouse: the editor focuses the text box on load; otherwise reach it with Tab
    for (let i = 0; i < 40 && !(await editor.text(page).evaluate((el) => el === document.activeElement)); i += 1) {
      await page.keyboard.press('Tab');
    }
    await expect(editor.text(page)).toBeFocused();
    await page.keyboard.type('Bienvenido');
    await expect(editor.text(page)).toHaveValue('Bienvenido');
    expectEntered(page, 'Bienvenido');
    await shot(page, 'typed with the keyboard, focus visible');
    await page.keyboard.press('Control+Enter');
    savedByKeyboard(page);
    await page.waitForLoadState('networkidle');
    await shot(page, 'saved with Ctrl+Enter');
    expect(await unit('Welcome')).toMatchObject({ target: ['Bienvenido'], state: STATE.TRANSLATED });
  });

  test('E1: 1201 characters are refused with an error, string unchanged', async ({ rolePage, shot }) => {
    const page = await rolePage('translator');
    await openEditor(page, 'Welcome');
    await fillText(page, 'x'.repeat(H + 1));
    await save(page);
    await expect(page.getByText('Translation text too long!').first()).toBeVisible();
    await shot(page, 'refused with error');
    expect(await unit('Welcome')).toMatchObject({ target: [''], state: STATE.EMPTY });
  });

  test('E2: the session expired -> the save is not stored and the user must sign in again', async ({ rolePage, shot }, testInfo) => {
    const page = await rolePage('translator');
    await openEditor(page, 'Welcome');
    await fillText(page, 'Bienvenido');
    await page.context().clearCookies({ name: 'sessionid' });  // the session ends while the user is typing
    await save(page);
    await shot(page, 'after save with an expired session');
    testInfo.annotations.push({ type: 'result', description: `${page.url()} | ${(await page.locator('h1, h2, .alert').first().innerText().catch(() => '')).trim()}` });
    await expect(page.locator('textarea[name=target_0]')).toHaveCount(0);           // no editor without a session
    await expect(page.locator('a[href^="/accounts/login/"]').first()).toBeVisible(); // a way to sign in again
    expect(await unit('Welcome')).toMatchObject({ target: [''], state: STATE.EMPTY });
  });
});
