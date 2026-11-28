// UC-02 Correct a translation that was sent back (translator). docs/use-cases.md
import { editor, expect, fillText, openEditor, save, test } from '../lib/fixtures.js';
import { N, STATE, changeCount, setUnit, unit } from '../lib/weblate.js';

test.describe('UC-02 Correct a translation that was sent back', () => {
  test.beforeEach(async () => { await setUnit('Welcome', 'Bienvenid', STATE.NEEDS_EDITING); });

  test('main: translator corrects the text and clears Needs editing -> Translated (20)', async ({ rolePage, shot }) => {
    const page = await rolePage('translator');
    await openEditor(page, 'Welcome');
    await expect(editor.needsEditing(page)).toBeChecked();
    await shot(page, 'sent back, needs editing ticked');
    await fillText(page, 'Bienvenido');
    await editor.needsEditing(page).uncheck();
    await save(page);
    await shot(page, 'after save');
    expect(await unit('Welcome')).toMatchObject({ target: ['Bienvenido'], state: STATE.TRANSLATED });
  });

  test('A1: keeping Needs editing ticked stays Needs editing (10)', async ({ rolePage, shot }) => {
    const page = await rolePage('translator');
    await openEditor(page, 'Welcome');
    await fillText(page, 'Bienvenido');
    // Observed: editing the text makes Weblate's editor clear the Needs editing tick (OBS-14); tick it again
    await expect(editor.needsEditing(page)).not.toBeChecked();
    await shot(page, 'tick cleared by editing the text');
    await editor.needsEditing(page).check();
    await save(page);
    await shot(page, 'after save');
    expect(await unit('Welcome')).toMatchObject({ target: ['Bienvenido'], state: STATE.NEEDS_EDITING });
  });

  test('A2: re-saving identical text changes nothing and adds no history entry', async ({ rolePage, shot }) => {
    const page = await rolePage('translator');
    await openEditor(page, 'Welcome');
    const before = await changeCount();
    await save(page);
    await shot(page, 'after identical save');
    expect(await unit('Welcome')).toMatchObject({ target: ['Bienvenid'], state: STATE.NEEDS_EDITING });
    expect(await changeCount()).toBe(before);
  });

  test('E1: text over N (21) is saved as Needs rewriting (11) with the check shown', async ({ rolePage, shot }) => {
    const page = await rolePage('translator');
    await openEditor(page, 'Welcome');
    await fillText(page, 'x'.repeat(N + 1));
    await editor.needsEditing(page).uncheck();
    await save(page);
    await expect(page.getByText('Maximum length of translation').first()).toBeVisible();
    await shot(page, 'saved as needs rewriting');
    expect(await unit('Welcome')).toMatchObject({ target: ['x'.repeat(N + 1)], state: STATE.NEEDS_REWRITING });
  });

  test('E2: the string was approved meanwhile -> the save is refused', async ({ rolePage, shot }, testInfo) => {
    const page = await rolePage('translator');
    await openEditor(page, 'Welcome');
    await fillText(page, 'Bienvenido');
    await editor.needsEditing(page).uncheck();
    await setUnit('Welcome', 'Bienvenida', STATE.APPROVED);  // a reviewer approves another text meanwhile
    await save(page);
    const alert = page.locator('.alert-danger').first();
    await expect(alert).toBeVisible();
    testInfo.annotations.push({ type: 'message', description: (await alert.innerText()).trim() });
    await shot(page, 'save refused');
    expect(await unit('Welcome')).toMatchObject({ target: ['Bienvenida'], state: STATE.APPROVED });
  });
});
