# CI/CD Evidence

This page is the evidence that ShiftWise AI is built, tested and deployed automatically.
Everything below comes from the pipeline run for the final merge to `main`, plus a local
run of the image that pipeline published. How the pipeline works and how to deploy the
image are explained in [deployment.md](deployment.md).

| | |
|---|---|
| Workflow | [.github/workflows/ci.yml](../.github/workflows/ci.yml) |
| Run | [CI #181](https://github.com/ktwerts/495-group6/actions/runs/47942866569), triggered by the push that merged PR #31 into `main` |
| Commit | `20714d1` |
| Started / finished | 2026-12-07 23:17:20 / 23:22:19 UTC (4 min 59 s) |
| Result | All 8 jobs passed |
| Published image | [`ghcr.io/ktwerts/495-group6`](https://github.com/ktwerts/495-group6/pkgs/container/495-group6), tags `latest` and `sha-20714d1` |

Screenshots were taken on 2026-12-08 while signed out of GitHub, so they show what anyone
with the repository link can see.

## 1. Continuous integration runs on every change

Every push and pull request runs the CI workflow. The history for `main` shows each merged
pull request with its own run.

![CI run history for the main branch](ci/01-actions-main-history.png)

_Figure 1. GitHub Actions run history for `main`. Each row is a merged pull request._

A few older runs show as cancelled rather than passed. The workflow cancels a run when a
newer commit arrives on the same branch (`concurrency: cancel-in-progress`), so only the
newest commit is checked. For example, run #177 for PR #29 was cancelled 24 seconds in
because PR #30 merged right after it, and run #178 then passed.

## 2. The full pipeline passed for the final merge

![CI run #181 summary](ci/02-pipeline-run-summary.png)

_Figure 2. Run #181 for commit `20714d1`: every job passed, and the run uploaded five
artifacts (test and coverage reports for each Python version, plus two Docker build
records)._

![Pipeline graph for run #181](ci/03-pipeline-graph.png)

_Figure 3. Job order. Lint and the security scan run first, the test matrix runs on
Python 3.11, 3.12 and 3.13, and then the build check, the container check and the deploy
run in sequence. Each stage runs only if the stages before it passed._

| Job | What it checks | Time |
|-----|----------------|-----:|
| Lint (ruff) | Lint rules and formatting | 8 s |
| Security scan (bandit + pip-audit) | Static security analysis and known-vulnerable dependencies | 16 s |
| Tests (Python 3.11, 3.12, 3.13) | Full test suite with an 80% coverage gate | 1 min 23 s – 2 min 19 s |
| Build check (app boots + seeds) | Seeds a database and smoke-tests the main endpoints | 25 s |
| Container (build + smoke test) | Builds the production image, starts it, and checks health, login, every page and a forecast | 1 min 15 s |
| Deploy (publish image to GitHub Container Registry) | Publishes the image and records a `production` deployment | 41 s |

### Test and coverage results from this run

These numbers come from the `test-reports-py3.x` artifacts that run #181 uploaded
(`test-results.xml` and `coverage.xml`):

| Python | Tests | Passed | Failed | Skipped | Line coverage |
|--------|------:|-------:|-------:|--------:|--------------:|
| 3.11 | 310 | 309 | 0 | 1 | 97.4% (1,147 of 1,178 lines) |
| 3.12 | 310 | 309 | 0 | 1 | 97.4% (1,147 of 1,178 lines) |
| 3.13 | 310 | 309 | 0 | 1 | 97.4% (1,147 of 1,178 lines) |

The skipped test is explained in [quality-metrics.md](quality-metrics.md#tests).

## 3. Continuous deployment to GitHub Container Registry

The Deploy job runs only for `main`. It builds the image, publishes it as
`ghcr.io/ktwerts/495-group6:latest` and `:sha-<commit>`, and records a deployment to the
`production` environment.

![Published container image on GitHub Container Registry](ci/04-ghcr-package.png)

_Figure 4. The public package page for the image published by run #181, tagged `latest` and
`sha-20714d1`._

GitHub's deployment record for this run (from the GitHub API):

| Field | Value |
|-------|-------|
| Environment | `production` |
| Deployment ID | 8363485120 |
| Commit | `20714d1` |
| Status | `in_progress` at 23:21:39 UTC, then `success` at 23:22:19 UTC |
| Environment URL | https://github.com/ktwerts/495-group6/pkgs/container/495-group6 |

## 4. The deployed image runs and serves the app

Before anything is published, the Container job proves the production image works. On
every run it:

1. Builds the image from the `Dockerfile` (a non-root user, served by Waitress on port 8000).
2. Seeds a database into a Docker volume and starts the container.
3. Waits for `/health` and checks that the response comes from Waitress.
4. Signs in as `manager` and loads `/`, `/employees`, `/schedule` and `/forecast`.
5. Calls `/api/forecast` and checks that the random forest returned a 7-day forecast.

Run #181 passed all of these checks before the Deploy job started. The end of the
"Smoke-test the running container" and "Container logs" steps from that run's log:

```text
2026-12-07T23:21:28Z Server: waitress
2026-12-07T23:21:28Z {"id":1,"role":"manager","username":"manager"}
2026-12-07T23:21:29Z Container smoke test OK
2026-12-07T23:21:29Z INFO:waitress:Serving on http://0.0.0.0:8000
```

The Deploy job then built the image again from the same commit and `Dockerfile`, using the
same build cache, and published it as `latest` and `sha-20714d1`.

To run the published image yourself, follow
[deployment.md](deployment.md#run-with-docker-recommended):

```bash
docker pull ghcr.io/ktwerts/495-group6:sha-20714d1
```

## Where to find this evidence on GitHub

- Run #181 summary, jobs and artifacts:
  https://github.com/ktwerts/495-group6/actions/runs/47942866569
- All CI runs: https://github.com/ktwerts/495-group6/actions/workflows/ci.yml
- Published image: https://github.com/ktwerts/495-group6/pkgs/container/495-group6

GitHub deletes workflow logs and artifacts after a retention period, so the screenshots and
tables on this page keep the evidence after the links expire.
