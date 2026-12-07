# Code Quality Metrics

This page collects the evidence for code reviews, test coverage, performance and AI
accuracy in one place. The numbers are a snapshot taken on 2026-12-06 from `main` with
the `fix/account-login` changes merged. Every pull request and every push to `main`
recomputes them in [GitHub Actions](https://github.com/ktwerts/495-group6/actions);
each test job's summary shows the current test count and coverage.

## Summary

| Metric | Result | Target |
|--------|--------|--------|
| Automated tests | 309 passed, 1 skipped, 0 failed | All pass |
| Line coverage | 97.4% (1,178 statements, 31 missed) | At least 80%, enforced by CI |
| Lint and formatting | `ruff check` and `ruff format --check` clean | No findings |
| Static security scan | `bandit -ll` reports no medium or high issues | No findings |
| Dependency audit | `pip-audit` reports no known vulnerabilities | No findings |
| Replacement ranking, 50 employees | about 3 ms | Under 1 s |
| 31-day forecast, model trained | about 0.1 s | Under 1 s |
| Model training, 180 days of history | about 0.13 s | Under 10 s |
| Model error (MAE) vs. weekday baseline | 0.49 vs. 0.57 staff per day | Model beats baseline |

## Tests

Tests run on Python 3.11, 3.12 and 3.13 in CI. Each test gets a fresh temporary database
(`tests/conftest.py`).

| Test file | Tests | What it covers |
|-----------|------:|----------------|
| `test_app.py` | 18 | App factory, pages, layout per role, seed and init-db commands |
| `test_auth.py` | 32 | Login, logout, roles, account creation, employee links, rate limiting |
| `test_employees.py` | 65 | Employee records, availability, qualifications, hours, deactivation |
| `test_scheduling.py` | 81 | Shifts, assignment rules, absences, replacements, My Shifts |
| `test_forecasting.py` | 50 | Features, model training, evaluation, baseline fallback |
| `test_forecast_api.py` | 27 | Forecast and train endpoints, input checks, the Forecast page |
| `test_staffing_history.py` | 17 | Synthetic history generation and storage |
| `test_validation.py` | 10 | Shared input parsing |
| `test_integration.py` | 7 | Cross-module flows, such as an absence and an approved replacement changing the forecast |
| `test_performance.py` | 3 | Speed limits in the table above |
| **Total** | **310** | 309 pass; 1 is skipped on purpose (see below) |

The skipped test is `test_employee_can_only_view_own_record` in `tests/test_employees.py`.
It covers an employee self-service record endpoint that is out of scope; employees see
their own shifts through `GET /api/my-shifts` instead.

## Coverage

CI fails any test job below 80% line coverage (`--cov-fail-under=80`) and uploads
`coverage.xml` with the JUnit results as the `test-reports-py3.x` artifacts on each run.

Every file not listed below has 100% coverage.

| File | Coverage | Not covered |
|------|---------:|-------------|
| `app/__init__.py` | 94% | Default database path when none is configured; employee record missing behind a login |
| `app/auth/routes.py` | 98% | Rendering the login page directly from the auth blueprint |
| `app/auth/service.py` | 98% | Invalid role error |
| `app/employees/service.py` | 98% | Availability end-before-start check; a slot removed by another request |
| `app/errors.py` | 82% | The handler for unexpected server errors |
| `app/scheduling/constraints.py` | 95% | Shift end-before-start in the eligibility check; qualifications given as comma-separated text |
| `app/scheduling/service.py` | 93% | Input checks when creating shifts, a few date errors, recommendations for a shift that is not open |

To produce the same report locally:

```bash
pytest --cov=app --cov-report=term-missing
```

## Performance benchmarks

`tests/test_performance.py` fails the build if a key operation becomes slower than its
limit. The limits are generous so they pass on slow CI runners but still catch real
regressions, such as retraining the model on every request or running a query per
employee.

| Benchmark | Workload | Limit | Measured (median of 5 runs) |
|-----------|----------|------:|----------------------------:|
| Health check | One request | 0.5 s | 0.2 ms |
| Replacement recommendations | 50 eligible employees, `limit=50` | 1 s | 2.8 ms |
| Forecast | 31 days, model already trained | 1 s | 96 ms |
| Model training | 180 days of history (the test uses 365) | 10 s | 126 ms |

Measured locally on Windows with Python 3.13. CI also prints the five slowest tests in
each test job's log (`--durations=5`).

## AI accuracy

The model is scored when it trains. The oldest 80% of the history trains it and the
newest 20% tests it, so it is never scored on days it learned from. The baseline predicts
the average staff needed for that weekday. Full method: [ai-feature.md](ai-feature.md).

| History | Test days | Model MAE | Baseline MAE | Improvement |
|---------|----------:|----------:|-------------:|------------:|
| 180 days ending 2026-12-05 | 36 | 0.488 | 0.574 | 15% lower error |

MAE is in staff per day. The synthetic history always ends yesterday, so these values
shift slightly from day to day; the Forecast page shows the current values. Because the
history is synthetic, this shows the pipeline works, not real-world accuracy (TD-3 in the
[technical debt log](technical-debt.md)).

## Code reviews

- Every change reaches `main` through a pull request that CI must pass.
- Formal peer reviews use the [peer review template](peer-review-template.md), which
  covers code quality, security, performance, integration and documentation. Completed
  reviews are in [docs/peer-reviews](peer-reviews/README.md).
- Changes made because of review feedback are recorded in each member's
  [refinement report](refinement-reports/).
- Shortcuts found during reviews are tracked with impact and mitigation in the
  [technical debt log](technical-debt.md).
