// FR-12 in the browser with a state-only concurrent change (Phase 06, closes the gap noted in browser-testing.md §4).
// In UC-02-E2 and UC-04-E1 the other user's change also changes the text, so Weblate's text-conflict check refuses
// the stale save first. Here the reviewer changes only the review state (text unchanged), so the text check passes
// and the review-state check (F08 forms.py L895-900 -> F11 Unit.validate_review_state) is what refuses the save.
// Both users act in their own signed-in browser window.
import { editor, expect, fillText, openEditor, save, test } from '../lib/fixtures.js';
import { STATE, changeCount, setUnit, unit } from '../lib/weblate.js';

// With review on, Weblate labels state 20 "Waiting for review" (get_state_label).
const STALE = 'The review state of this string has changed from Waiting for review to Needs editing while you were editing it.';

test.describe('FR-12 State-only concurrent change (two browser windows)', () => {
  test.beforeEach(async () => { await setUnit('Welcome', 'Bienvenido', STATE.TRANSLATED); });

  test('PW-FR12-01: reviewer sends the string back while the translator edits -> the stale save is refused', async ({ rolePage, shot }, testInfo) => {
    const translator = await rolePage('translator');
    await openEditor(translator, 'Welcome');                       // the editor shows state 20
    await expect(translator.locator('input[name=initial_state]')).toHaveValue(String(STATE.TRANSLATED));
    await fillText(translator, 'Bienvenido a SQE');
    await shot(translator, 'translator editing (state 20 shown)');

    const reviewer = await rolePage('reviewer');                  // second window: the reviewer
    await openEditor(reviewer, 'Welcome');
    await reviewer.locator(`input[name=review][value="${STATE.NEEDS_EDITING}"]`).check();
    await save(reviewer);
    await shot(reviewer, 'reviewer sent it back (text unchanged)');
    expect(await unit('Welcome')).toMatchObject({ target: ['Bienvenido'], state: STATE.NEEDS_EDITING });
    const changes = await changeCount();

    await save(translator);                                       // the translator's editor is now out of date
    const alert = translator.locator('.alert-danger').first();
    await expect(alert).toBeVisible();
    await expect(alert).toContainText(STALE);
    await expect(alert).not.toContainText('The translation of the string has changed meanwhile');
    testInfo.annotations.push({ type: 'message', description: (await alert.innerText()).trim() });
    await shot(translator, 'stale save refused with the FR-12 message');

    // postcondition: the reviewer's decision is kept, the translator's text was not stored, no history entry added
    expect(await unit('Welcome')).toMatchObject({ target: ['Bienvenido'], state: STATE.NEEDS_EDITING });
    expect(await changeCount()).toBe(changes);
  });

  test('PW-FR12-02: after reloading the editor the translator can save the correction', async ({ rolePage, shot }) => {
    const translator = await rolePage('translator');
    await openEditor(translator, 'Welcome');
    await setUnit('Welcome', 'Bienvenido', STATE.NEEDS_EDITING);  // state-only change by someone else
    await openEditor(translator, 'Welcome');                       // "Reload the editor", as the message says
    await expect(translator.locator('input[name=initial_state]')).toHaveValue(String(STATE.NEEDS_EDITING));
    await expect(editor.needsEditing(translator)).toBeChecked();
    await fillText(translator, 'Bienvenido a SQE');
    await editor.needsEditing(translator).uncheck();
    await save(translator);
    await shot(translator, 'saved after reload');
    expect(await unit('Welcome')).toMatchObject({ target: ['Bienvenido a SQE'], state: STATE.TRANSLATED });
  });
});
