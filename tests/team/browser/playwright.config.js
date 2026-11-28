// Phase 05 browser tests (Playwright 1.65.1, Chromium). Run with ./scripts/browser.ps1 (see docs/browser-testing.md).
// Evidence screenshots: Chromium runs as a normal (headed) window on a 1920x1080 virtual screen (xvfb-run), and
// lib/fixtures.js captures the whole screen with scrot, so each screenshot shows the real browser window with its tab
// bar and address bar. Traces and videos are off, so no typed value can end up in a report; passwords are only
// typed in lib/global-setup.js, outside the test report.
import { defineConfig } from '@playwright/test';

const out = process.env.SQE_OUT || '/work/out/browser';
// SQE_DESKTOP=1 (./scripts/browser.ps1 test -Desktop): the tests drive a real, maximized Microsoft Edge window on the
// Windows desktop and every evidence screenshot is a capture of the whole screen (scripts/capture-screen.ps1).
const desktop = process.env.SQE_DESKTOP === '1';
const browserUse = desktop
  ? { channel: 'msedge', headless: false, viewport: null, launchOptions: { args: ['--start-maximized', '--no-first-run'] } }
  : { headless: false, viewport: null, launchOptions: { args: ['--window-position=0,0', '--window-size=1920,1080', '--no-first-run', '--disable-infobars'] } };

export default defineConfig({
  testDir: './specs',
  workers: 1,                 // the tests share one Weblate fixture and restore it before every test
  fullyParallel: false,
  retries: 0,
  timeout: 90_000,
  expect: { timeout: 10_000 },
  outputDir: `${out}/test-results`,
  globalSetup: './lib/global-setup.js',
  reporter: [['list'], ['junit', { outputFile: `${out}/junit.xml` }], ['html', { outputFolder: `${out}/html`, open: 'never' }]],
  use: {
    baseURL: process.env.SQE_WEBLATE_URL || 'http://weblate:8080',
    ...browserUse,                                      // the page fills the 1920x1080 browser window
    // Phase 06 (./scripts/security.ps1 zap-flows): the browser traffic goes through the OWASP ZAP proxy, which
    // only records it and scans it passively
    ...(process.env.SQE_PROXY ? { proxy: { server: process.env.SQE_PROXY } } : {}),
    screenshot: 'off',
    trace: 'off',
    video: 'off',
    locale: 'en-US',
    timezoneId: 'UTC',
  },
});
