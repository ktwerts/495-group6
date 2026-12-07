# Deployment Guide

This guide covers running ShiftWise AI in production and how the CI/CD pipeline delivers
it. For a local development setup, see [Getting started](../README.md#getting-started).

## How releases are delivered

Every merge to `main` runs the full pipeline in
[.github/workflows/ci.yml](../.github/workflows/ci.yml). Each stage must pass before the
next one starts:

```mermaid
flowchart LR
    L["Lint<br/>ruff"] --> B
    Sec["Security<br/>bandit + pip-audit"] --> B
    T["Tests<br/>pytest on 3.11–3.13,<br/>80% coverage gate"] --> B["Build check<br/>seed + smoke test"]
    B --> C["Container<br/>build image,<br/>smoke-test it running"]
    L --> C
    C -->|"main only"| D["Deploy<br/>publish image to<br/>GitHub Container Registry"]
```

- **Container** runs on every branch and pull request. It builds the production image,
  seeds a database in a volume, starts the container, and checks the health endpoint,
  login, every page and a forecast against the running server.
- **Deploy** runs only for `main`. It publishes the image to GitHub Container Registry as
  `ghcr.io/ktwerts/495-group6:latest` and as `sha-<commit>`, records a deployment to the
  `production` environment on GitHub, and writes the image digest to the run summary.
  It can also be started by hand from the Actions tab (**Run workflow** on `main`).

The published image is the release artifact: any server with Docker can pull and run the
exact build that passed every check. Screenshots of a passing pipeline and a running
container are in [ci-evidence.md](ci-evidence.md).

## Run with Docker (recommended)

Requirements: Docker 24 or newer.

1. **Get the image.** Pull the published build:

   ```bash
   docker pull ghcr.io/ktwerts/495-group6:latest
   ```

   Or build it from a checkout of this repository:

   ```bash
   docker build -t ghcr.io/ktwerts/495-group6:latest .
   ```

2. **Create a secret key** and keep it somewhere safe. Changing it signs everyone out.

   ```bash
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

3. **Create an environment file**, for example `shiftwise.env`, outside the repository:

   ```bash
   SHIFTWISE_SECRET_KEY=<the key from step 2>
   SHIFTWISE_ADMIN_PASSWORD=<password for the manager login>
   SHIFTWISE_EMPLOYEE_PASSWORD=<password for the demo employee login>
   ```

4. **Load the starting data** into a named volume. This creates the `manager` and
   `employee` logins, demo employees and shifts, and 180 days of staffing history for the
   model:

   ```bash
   docker run --rm --env-file shiftwise.env -v shiftwise-data:/app/instance \
     ghcr.io/ktwerts/495-group6:latest flask --app run seed
   ```

   Run this only once. Seeding again wipes the database.

5. **Start the server:**

   ```bash
   docker run -d --name shiftwise --restart unless-stopped \
     --env-file shiftwise.env -v shiftwise-data:/app/instance -p 8000:8000 \
     ghcr.io/ktwerts/495-group6:latest
   ```

6. **Check it** at <http://localhost:8000> and sign in as `manager`. Docker reports the
   container as `healthy` once `/health` responds:

   ```bash
   docker ps --filter name=shiftwise
   ```

### Upgrade to a new release

The database and trained model live in the `shiftwise-data` volume, so replacing the
container keeps them:

```bash
docker pull ghcr.io/ktwerts/495-group6:latest
docker stop shiftwise && docker rm shiftwise
```

Then run step 5 again. If a release changes `app/schema.sql`, the database must be
recreated with step 4, which wipes existing data.

### Back up the data

```bash
docker run --rm -v shiftwise-data:/data -v "$(pwd)":/backup python:3.12-slim \
  cp /data/shiftwise.sqlite /backup/shiftwise-backup.sqlite
```

## Run without Docker

On any machine with Python 3.11 or newer:

```bash
pip install -r requirements.txt
export SHIFTWISE_ENV=production
export SHIFTWISE_SECRET_KEY=<long random key>
export SHIFTWISE_ADMIN_PASSWORD=<manager password>
flask --app run seed          # once; wipes existing data
waitress-serve --host=0.0.0.0 --port=8000 run:app
```

On Windows PowerShell, set variables with `$env:SHIFTWISE_ENV = "production"` and so on.
The settings can also go in a `.env` file next to `run.py`.

Use `waitress-serve`, not `python run.py`. `run.py` starts Flask's development server,
which is single-user and not secure enough for production.

## Production settings

| Variable | Required | Purpose |
|----------|----------|---------|
| `SHIFTWISE_ENV` | Yes (the image sets `production`) | `production` turns on secure cookies and requires a secret key |
| `SHIFTWISE_SECRET_KEY` | Yes | Signs session cookies. The app refuses to start in production without it |
| `SHIFTWISE_ADMIN_PASSWORD` | For seeding | Password for the `manager` login. Generated and printed if blank |
| `SHIFTWISE_EMPLOYEE_PASSWORD` | For seeding | Password for the demo `employee` login. Generated and printed if blank |
| `SHIFTWISE_DATABASE` | No | SQLite file path. Default: `instance/shiftwise.sqlite` (`/app/instance` in the image) |
| `SHIFTWISE_MODEL_PATH` | No | Trained model path. Default: `instance/staffing_model.joblib` |
| `SHIFTWISE_LOGIN_RATE_LIMIT` | No | Failed logins allowed per IP. Default: `5 per minute` |
| `SHIFTWISE_LOGIN_USERNAME_RATE_LIMIT` | No | Failed logins allowed per username. Default: `20 per hour` |

## Security checklist

- **Use HTTPS.** Production cookies are marked `Secure`, so browsers only send them over
  HTTPS. Signing in works on `http://localhost` for testing, but a server reached by name
  or IP address needs HTTPS, for example a reverse proxy such as Caddy or nginx in front of
  port 8000.
- **Keep secrets out of the repository.** Pass them with `--env-file` or your host's
  secret settings. `.env` is ignored by git and excluded from the image.
- **The container runs as an unprivileged user** (`shiftwise`, uid 1000), not root.
- **Run one container.** Login rate limits are kept in memory, so several containers or
  worker processes would each keep separate counts (TD-1 in the
  [technical debt log](technical-debt.md)). Waitress serves requests on multiple threads
  within the one process.
- **Behind a reverse proxy**, every request appears to come from the proxy's address, so
  the per-IP login limit is shared by all users. The per-username limit still applies.
  Forwarding the client address safely needs a code change (Werkzeug's `ProxyFix`), which
  is not included yet.

## Troubleshooting

| Problem | Fix |
|---------|-----|
| Container exits with `SHIFTWISE_SECRET_KEY must be set in production` | Add the key to the environment file and pass `--env-file` |
| Login succeeds but the next page asks you to sign in again | You are using plain HTTP on an address other than `localhost`. Put the app behind HTTPS |
| Forecast says to run `flask seed` | The database has no staffing history. Run step 4 |
| `docker ps` shows `unhealthy` | Check `docker logs shiftwise`. The health check calls `/health` inside the container |
| Lost the generated passwords | Run step 4 again with passwords in the environment file. This wipes existing data |
