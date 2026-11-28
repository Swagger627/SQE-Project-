// UC-04 Send a translation back for editing (reviewer). docs/use-cases.md
import { editor, expect, fillText, openEditor, save, test } from '../lib/fixtures.js';
import { H, STATE, setUnit, unit } from '../lib/weblate.js';

const review = (page, state) => page.locator(`input[name=review][value="${state}"]`);

test.describe('UC-04 Send a translation back for editing', () => {
  test('main: reviewer selects Needs editing on a translated string -> 10', async ({ rolePage, shot }) => {
    await setUnit('Welcome', 'Bienvenido', STATE.TRANSLATED);
    const page = await rolePage('reviewer');
    await openEditor(page, 'Welcome');
    await review(page, STATE.NEEDS_EDITING).check();
    await shot(page, 'needs editing selected');
    await save(page);
    await shot(page, 'after save');
    expect(await unit('Welcome')).toMatchObject({ target: ['Bienvenido'], state: STATE.NEEDS_EDITING });
  });

  test('A1: an approved string is sent back to Needs editing (30 -> 10)', async ({ rolePage, shot }) => {
    await setUnit('Welcome', 'Bienvenido', STATE.APPROVED);
    const page = await rolePage('reviewer');
    await openEditor(page, 'Welcome');
    await review(page, STATE.NEEDS_EDITING).check();
    await save(page);
    await shot(page, 'after save');
    expect(await unit('Welcome')).toMatchObject({ target: ['Bienvenido'], state: STATE.NEEDS_EDITING });
  });

  test('A2: an approved string is set back to Waiting for review (30 -> 20)', async ({ rolePage, shot }) => {
    await setUnit('Welcome', 'Bienvenido', STATE.APPROVED);
    const page = await rolePage('reviewer');
    await openEditor(page, 'Welcome');
    await review(page, STATE.TRANSLATED).check();
    await shot(page, 'waiting for review selected');
    await save(page);
    await shot(page, 'after save');
    expect(await unit('Welcome')).toMatchObject({ target: ['Bienvenido'], state: STATE.TRANSLATED });
  });

  test('E1: the translation changed meanwhile -> the save is refused', async ({ rolePage, shot }, testInfo) => {
    await setUnit('Welcome', 'Bienvenido', STATE.TRANSLATED);
    const page = await rolePage('reviewer');
    await openEditor(page, 'Welcome');
    await review(page, STATE.NEEDS_EDITING).check();
    await setUnit('Welcome', 'Hola', STATE.TRANSLATED);  // someone else saves another text meanwhile
    await save(page);
    const alert = page.locator('.alert-danger').first();
    await expect(alert).toBeVisible();
    testInfo.annotations.push({ type: 'message', description: (await alert.innerText()).trim() });
    await shot(page, 'save refused');
    expect(await unit('Welcome')).toMatchObject({ target: ['Hola'], state: STATE.TRANSLATED });
  });

  test('E2: sending back with a text longer than H is refused, string unchanged', async ({ rolePage, shot }) => {
    await setUnit('Welcome', 'Bienvenido', STATE.TRANSLATED);
    const page = await rolePage('reviewer');
    await openEditor(page, 'Welcome');
    await fillText(page, 'x'.repeat(H + 1));
    await review(page, STATE.NEEDS_EDITING).check();
    await save(page);
    await expect(page.getByText('Translation text too long!').first()).toBeVisible();
    await shot(page, 'refused with error');
    expect(await unit('Welcome')).toMatchObject({ target: ['Bienvenido'], state: STATE.TRANSLATED });
  });
});
