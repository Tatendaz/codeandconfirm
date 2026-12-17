# Feature: a QA worker can verify its own run account's email

**Branch:** feat/worker-verify-email
**Date:** 2026-12-18

## Summary
On a real development backend, a QA worker can now run `ccbackend verify-email <email>` for an account
it created in this run. Then it can test flows that need a verified email.

## Why
Run accounts use `@example.test`, which gets no mail. On familytreeapp, a shared tree needs a verified
email. Run `20261217-082017-46e1ed` (familytreeapp PR #391, a Leave tree fix) ended BLOCKED on both
platforms: the workers could sign up, but could never join a shared tree, so they could not leave one.
The owner chose to let the run verify its own accounts on the development project only (2026-12-18).

## What changed
- `firebase_real.verify_email()` checks the email (`cac-<run-id>-…@example.test` of this run), the
  project (`allowed_project_ids`) and the key (a service account of that project). Then it runs the
  repo's `[backend.verify_email].command` with the key and reads its `VERIFY_RESULT` line.
- New `ccbackend` command (`backend_cli.py`). The coordinator puts it in the run's `bin/` next to
  `ccdevice`. It finds the run through `CAC_RUN_ID` and uses the run's configuration snapshot.
- The worker task says the command exists, when the repo configures it. The worker never sees the key.
- `codeandconfirm doctor` shows whether the command is set.

## Notes
Docs: `docs/real-backend.md` (Verified email). Tests: `tests/test_firebase_real.py`.
