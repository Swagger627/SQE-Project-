// UC-01 Translate an untranslated string (translator). docs/use-cases.md
import { editor, expect, fillText, openEditor, save, test } from '../lib/fixtures.js';
import { H, STATE, unit } from '../lib/weblate.js';

test.describe('UC-01 Translate an untranslated string', () => {
  test('main: translator enters text and saves -> Translated (20)', async ({ rolePage, shot }) => {
    const page = await rolePage('translator');
    await openEditor(page, 'Welcome');
    await shot(page, 'editor before');
    await fillText(page, 'Bienvenido');
    await shot(page, 'text entered');
    await save(page);
    await shot(page, 'after save');
    expect(await unit('Welcome')).toMatchObject({ target: ['Bienvenido'], state: STATE.TRANSLATED });
    await expect(editor.text(page)).toHaveValue('Bienvenido');
  });

  test('A1: Save and continue moves to the next string', async ({ rolePage, shot }) => {
    const page = await rolePage('translator');
    await openEditor(page, 'Welcome');
    await fillText(page, 'Bienvenido');
    await save(page, 'continue');
    await shot(page, 'next string shown');
    const next = await unit('Save changes');  // the editor now holds the second string (position 2 / 5)
    await expect(editor.checksum(page)).toHaveValue(next.url.split('checksum=')[1]);
    expect(await unit('Welcome')).toMatchObject({ target: ['Bienvenido'], state: STATE.TRANSLATED });
  });

  test('A2: ticking Needs editing saves as Needs editing (10)', async ({ rolePage, shot }) => {
    const page = await rolePage('translator');
    await openEditor(page, 'Welcome');
    await fillText(page, 'Bienvenido');
    await editor.needsEditing(page).check();
    await shot(page, 'needs editing ticked');
    await save(page);
    await shot(page, 'after save');
    expect(await unit('Welcome')).toMatchObject({ target: ['Bienvenido'], state: STATE.NEEDS_EDITING });
  });

  test('E1: text longer than H (1201) is refused, string unchanged', async ({ rolePage, shot }) => {
    const page = await rolePage('translator');
    await openEditor(page, 'Welcome');
    await fillText(page, 'x'.repeat(H + 1));
    await save(page);
    await expect(page.getByText('Translation text too long!').first()).toBeVisible();
    await shot(page, 'refused with error');
    expect(await unit('Welcome')).toMatchObject({ target: [''], state: STATE.EMPTY });
  });

  test('E2: saving empty text leaves the string untranslated (0)', async ({ rolePage, shot }) => {
    const page = await rolePage('translator');
    await openEditor(page, 'Welcome');
    await fillText(page, '');
    await save(page);
    await shot(page, 'after saving empty text');
    expect(await unit('Welcome')).toMatchObject({ target: [''], state: STATE.EMPTY });
  });
});
