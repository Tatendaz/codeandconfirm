# Session: a QA worker can verify its own run account's email

**Branch:** feat/worker-verify-email
**Date:** 2026-12-18

## Prompt
> In the familytreeapp repo, run the e2e QA runs for PRs #391 and #395, one after the other, and report
> whether each published a pass.

#391 ended BLOCKED: the workers could not get a verified email, so they could not join a shared tree.
The owner picked option 1:

> 1 (let the QA run verify test accounts with admin access on kintree-dev only, then run #391 again)

## Steps
- Found that familytreeapp already has `firebase/functions/scripts/verify-test-email.js` (#390). It is
  limited to kintree-dev and one run's prefix, but the QA worker was told not to use admin access.
- Added `firebase_real.verify_email()` and the `ccbackend verify-email` command. The run writes it to
  its `bin/` next to `ccdevice`. The worker task names it when `[backend.verify_email]` is set.
- Added a `doctor` row, docs in `docs/real-backend.md` and `docs/trust-boundaries.md`, and tests.

## Decisions
- The worker gets a narrow command, not the key. `ccbackend` checks the account, the project and the key
  first, and the repo's script checks the project and prefix again.
- Only the real development backend. The emulator profile is not changed.
