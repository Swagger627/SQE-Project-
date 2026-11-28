// Synthetic test accounts from the git-ignored local/sqe-accounts.env (mounted read-only at /secrets). Values are never printed.
import fs from 'node:fs';

const file = process.env.SQE_ACCOUNTS || '/secrets/sqe-accounts.env';
export const ACCOUNTS = Object.fromEntries(
  fs.readFileSync(file, 'utf8').split('\n').filter((l) => l.includes('=') && !l.startsWith('#'))
    .map((l) => [l.slice(0, l.indexOf('=')), l.slice(l.indexOf('=') + 1).trim()]));
export const BASE = process.env.SQE_WEBLATE_URL || 'http://weblate:8080';
export const OUT = process.env.SQE_OUT || '/work/out/browser';
export const DESKTOP = process.env.SQE_DESKTOP === '1';
// storage states with session cookies: a temporary folder, never saved in the repository or the evidence
export const AUTH_DIR = process.env.SQE_AUTH_DIR || '/tmp/sqe-auth';
export const ROLES = { translator: 'sqe_translator', reviewer: 'sqe_reviewer', outsider: 'sqe_outsider' };
