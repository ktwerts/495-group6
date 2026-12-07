# Final Interface Verification

Verified on December 4, 2026, against merged main commit `c2afe25`.

## Automated checks

- Local environment: macOS, Python 3.14.5.
- Ruff lint and formatting checks passed.
- Bandit security checks passed.
- Full suite: 278 passed, 1 skipped.
- Line coverage: 97.33%, exceeding the 80% gate.
- The remaining skip covers the deferred employee self-service profile
  endpoint. Employee schedule access is implemented separately.

## Browser verification

- Employee name edits update the availability dropdown and deactivation
  confirmation.
- VoiceOver announces the Deactivate button using the updated name.
- Deactivation is blocked when assigned shifts exist today or later.
- Employee My Shifts displays seeded assignments for the linked account.
- A range beyond the seeded week displays the empty-state message.
- Returning to the original range reloads assigned shifts.
- Employee schedule views provide no manager assignment or approval controls.

The final browser checks used a freshly seeded verification database.

## Scope and remaining work

These checks verify the combined employee-management and employee-schedule
interfaces after PRs #22–#26 were merged.

Hosted deployment verification and AI evaluation on representative real
staffing data remain separate team responsibilities. The login/session
revocation behavior is covered by automated tests; this final browser pass
did not independently exercise an already-open session after deactivation.