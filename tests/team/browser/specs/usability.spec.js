// Usability task tests (G8, NFR-02). Two tasks a translator does every day, one with a refused value and a
// correction. Measured from the real run: success, time on task, user actions, errors met, and whether the error
// tells the user what to do. Results: out/browser/usability.json; analysed in docs/browser-testing.md.
// Time on task excludes the evidence screenshots taken during the task (a full-screen capture takes about 2 s on
// the laptop); the capture time is recorded separately as captureMs.
import fs from 'node:fs';
import path from 'node:path';
import { editor, expect, fillText, openEditor, save, test } from '../lib/fixtures.js';
import { OUT } from '../lib/env.js';
import { N, STATE, unit } from '../lib/weblate.js';

// shot() wrapped so its duration can be taken out of the task time
function timed(shot) {
  const t = { captureMs: 0 };
  t.shot = async (page, name) => { const s = Date.now(); await shot(page, name); t.captureMs += Date.now() - s; };
  return t;
}

function record(task) {
  const file = path.join(OUT, 'usability.json');
  const all = fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, 'utf8')) : {};
  all[task.id] = task;
  fs.mkdirSync(OUT, { recursive: true });
  fs.writeFileSync(file, JSON.stringify(all, null, 1));
}

test.describe('Usability tasks', () => {
  test('UT-01 translate an untranslated string (UC-01 main)', async ({ rolePage, shot: rawShot }) => {
    const page = await rolePage('translator');
    const t = timed(rawShot); const shot = t.shot;
    const t0 = Date.now();
    await openEditor(page, 'Welcome');                       // action 1: open the string
    await fillText(page, 'Bienvenido');                      // action 2: type the translation
    await shot(page, 'task 1 typed');
    await save(page);                                        // action 3: save
    const excluded = t.captureMs; const ms = Date.now() - t0 - excluded;
    await shot(page, 'task 1 done');
    const u = await unit('Welcome');
    expect(u).toMatchObject({ target: ['Bienvenido'], state: STATE.TRANSLATED });
    record({ id: 'UT-01', task: 'Translate "Welcome"', success: true, actions: 3, errors: 0, timeMs: ms, captureMsExcluded: excluded,
      counterVisible: await page.getByText(/\d+\/20/).first().isVisible().catch(() => false) });
  });

  test('UT-02 over-length text: understand the problem and correct it (UC-06 main)', async ({ rolePage, shot: rawShot }) => {
    const page = await rolePage('translator');
    const t = timed(rawShot); const shot = t.shot;
    const t0 = Date.now();
    await openEditor(page, 'Welcome');                       // 1 open
    await fillText(page, 'Bienvenido a la aplicación');      // 2 type a natural, too-long translation (26 characters)
    const counter = await page.locator('.length-indicator, .badge').filter({ hasText: '/20' }).first().innerText().catch(() => '');
    await shot(page, 'task 2 typed, counter over the limit');
    await save(page);                                        // 3 save
    const check = page.getByText('Maximum length of translation').first();
    await expect(check).toBeVisible();
    const tFeedback = Date.now() - t0 - t.captureMs;
    const stored = await unit('Welcome');
    await shot(page, 'task 2 check shown after save');
    // the check panel explains the rule; the user shortens the text
    await fillText(page, 'Bienvenido');                      // 4 correct
    await editor.needsEditing(page).uncheck().catch(() => {}); // 5 clear Needs editing if Weblate ticked it
    await save(page);                                        // 6 save again
    const excluded = t.captureMs; const ms = Date.now() - t0 - excluded;
    await shot(page, 'task 2 corrected and saved');
    expect(await unit('Welcome')).toMatchObject({ target: ['Bienvenido'], state: STATE.TRANSLATED });
    record({ id: 'UT-02', task: 'Translate "Welcome" with a too-long first attempt, then correct it', success: true,
      actions: 6, errors: 1, timeMs: ms, timeToFeedbackMs: tFeedback, captureMsExcluded: excluded, counterBeforeSave: counter,
      firstAttemptStoredState: stored.state, explanationShown: 'Maximum length of translation',
      limitN: N });
  });
});
