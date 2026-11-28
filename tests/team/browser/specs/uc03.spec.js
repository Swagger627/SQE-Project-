// UC-03 Approve a translation (reviewer). docs/use-cases.md
import { editor, expect, fillText, openEditor, save, test } from '../lib/fixtures.js';
import { N, STATE, setReview, setUnit, unit } from '../lib/weblate.js';

const approve = (page) => page.locator('input[name=review][value="30"]');

test.describe('UC-03 Approve a translation', () => {
  test.beforeEach(async () => { await setUnit('Welcome', 'Bienvenido', STATE.TRANSLATED); });

  test('main: reviewer selects Approved and saves -> Approved (30)', async ({ rolePage, shot }) => {
    const page = await rolePage('reviewer');
    await openEditor(page, 'Welcome');
    await shot(page, 'reviewer sees the translated string');
    await approve(page).check();
    await shot(page, 'approved selected');
    await save(page);
    await shot(page, 'after save');
    expect(await unit('Welcome')).toMatchObject({ target: ['Bienvenido'], state: STATE.APPROVED });
  });

  test('A1: reviewer edits the text (within N) while approving', async ({ rolePage, shot }) => {
    const page = await rolePage('reviewer');
    await openEditor(page, 'Welcome');
    await fillText(page, 'Bienvenida');
    await approve(page).check();
    await save(page);
    await shot(page, 'after save');
    expect(await unit('Welcome')).toMatchObject({ target: ['Bienvenida'], state: STATE.APPROVED });
  });

  test('A2: approving with Save and continue moves to the next string', async ({ rolePage, shot }) => {
    const page = await rolePage('reviewer');
    await openEditor(page, 'Welcome');
    await approve(page).check();
    await save(page, 'continue');
    await shot(page, 'next string shown');
    const next = await unit('Save changes');
    await expect(editor.checksum(page)).toHaveValue(next.url.split('checksum=')[1]);
    expect(await unit('Welcome')).toMatchObject({ state: STATE.APPROVED });
  });

  test('E1: with review turned off there is no Approved choice', async ({ rolePage, shot }) => {
    await setReview(false);
    const page = await rolePage('reviewer');
    await openEditor(page, 'Welcome');
    await shot(page, 'review turned off');
    await expect(approve(page)).toHaveCount(0);
    await expect(editor.needsEditing(page)).toBeVisible();  // only the Needs editing checkbox remains
    expect(await unit('Welcome')).toMatchObject({ state: STATE.TRANSLATED });
  });

  test('E2: approving an over-length text stores Needs rewriting (11), not Approved', async ({ rolePage, shot }) => {
    const page = await rolePage('reviewer');
    await openEditor(page, 'Welcome');
    await fillText(page, 'x'.repeat(N + 1));
    await approve(page).check();
    await save(page);
    await expect(page.getByText('Maximum length of translation').first()).toBeVisible();
    await shot(page, 'stored as needs rewriting');
    expect(await unit('Welcome')).toMatchObject({ target: ['x'.repeat(N + 1)], state: STATE.NEEDS_REWRITING });
  });
});
