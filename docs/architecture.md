# Architecture

_Owner: Lead Architect_

> Keep the diagrams current as modules change.

## Overview

ShiftWise AI is a Flask application split into modules (blueprints). Each module has a
`routes.py` (HTTP layer) and a `service.py` (business logic). Modules talk to each other only
through **service functions**, never by querying another module's tables. This follows the
**decomposition** principle from the proposal.

```mermaid
flowchart LR
    UI["Browser UI<br/>(Jinja pages + JavaScript)"] -->|JSON over HTTP| R["Routes"]
    R --> A["auth"] & E["employees"] & S["scheduling"] & F["forecasting (AI)"]
    A -->|"get_employee()"| E
    S -->|"get_employee(), list_employees(),<br/>get_availability()"| E
    E -.->|"validate_*() before saving"| S
    F -->|"count_scheduled_staff_between()"| S
    A & E & S & F --> DB[("SQLite")]
    F --> M[("Saved model<br/>(joblib file)")]
```

The pages are server-rendered shells. Each page's JavaScript calls the JSON API with
`api()` from `app/static/js/app.js`, so the browser and any other client use the same
endpoints and the same rules.

## Module responsibilities

| Module | Owns tables | Depends on | Functions other modules call |
|--------|-------------|------------|------------------------------|
| auth | `users` | employees (`get_employee`) | `login_required`, `role_required`, `create_user` |
| employees | `employees`, `availability` | — at the service layer | `list_employees()`, `get_employee()`, `get_availability()` |
| scheduling | `shifts`, `absences`, `recommendations` | employees | `count_scheduled_staff()`, `count_scheduled_staff_between()`, and `validate_weekly_hour_limit()`, `validate_availability_change()`, `validate_qualification_change()`, `validate_employee_deactivation()` |
| forecasting | `staffing_history` | scheduling (`count_scheduled_staff_between`, falling back to `count_scheduled_staff`) | None; exposes `forecast()` and `train_model()` to its own routes |

At the service layer, dependencies point one way (forecasting → scheduling → employees),
which avoids circular imports. The one call in the other direction happens in the
employees **routes**: before saving a change to hours, availability, qualifications or
active status, `app/employees/routes.py` asks scheduling whether the change would break an
upcoming assignment, and returns `409` if it would.

### Employee lookup contract

`employees.service.get_employee(employee_id)` returns one employee,
including their ID, name, position, qualifications, weekly-hour limit,
active status, and weekly availability. Qualifications and availability
are returned as lists.

The lookup includes inactive records so callers can retrieve retained
employee information. An unknown ID raises the shared `NotFoundError`.
Scheduling uses this service for individual lookups and checks eligibility
before assignment.

## Key flows

### Absence → replacement → approval

```mermaid
sequenceDiagram
    actor Manager
    participant UI as Schedule page
    participant S as scheduling
    participant E as employees
    participant DB as SQLite

    Manager->>UI: Report absence on an assigned shift
    UI->>S: POST /api/absences {employee_id, date, reason}
    S->>DB: BEGIN IMMEDIATE, insert absence,<br/>reopen that employee's shifts on the date
    S-->>UI: 201 absence
    Manager->>UI: Find replacement on the open shift
    UI->>S: GET /api/shifts/{id}/recommendations?limit=50
    S->>E: list_employees() with availability
    S->>DB: Week's assigned shifts and the day's absences
    S->>S: check_assignment() for each employee,<br/>rank eligible ones by fewest hours that week
    S-->>UI: 200 candidates
    Manager->>UI: Approve a candidate
    UI->>S: POST /api/shifts/{id}/recommendations/approve
    S->>DB: BEGIN IMMEDIATE, recheck eligibility, assign
    S-->>UI: 200 assigned shift (or 409 with violations)
```

Approval rechecks every rule inside a write lock, so two managers approving at the same
time cannot double-book a shift or push someone past their weekly limit.

### Forecast → compare with the schedule

```mermaid
sequenceDiagram
    actor Manager
    participant UI as Forecast page
    participant F as forecasting
    participant S as scheduling
    participant DB as SQLite

    Manager->>UI: Open Forecast, pick start date and 7/14/31 days
    UI->>F: GET /api/forecast?start=…&days=…
    F->>DB: Count and latest date of staffing_history
    alt Cached model matches the history
        F->>F: Reuse the model in memory or the saved file
    else History changed or no model yet
        F->>DB: Load history
        F->>F: Train random forest, score it against the weekday baseline,<br/>save to MODEL_PATH
    end
    F->>S: count_scheduled_staff_between(start, end)
    S->>DB: One query: distinct assigned employees per day
    F->>F: Predict staff needed per day, gap = predicted − scheduled
    F-->>UI: 200 {method, metrics, days}
    UI-->>Manager: Gaps, coverage, chart and model accuracy
```

Assigning, unassigning or reporting an absence changes the scheduled counts, so the next
forecast request shows the updated gaps without retraining.

## Data model

The schema is in [app/schema.sql](../app/schema.sql). Dates are ISO text (`YYYY-MM-DD`)
and times are 24-hour text (`HH:MM`), so they sort and compare correctly as strings.

```mermaid
erDiagram
    employees ||--o{ availability : "has weekly slots"
    employees ||--o{ shifts : "is assigned"
    employees ||--o{ absences : "reports"
    employees |o--o{ users : "may log in as"
    shifts ||--o{ recommendations : "reserved"

    users {
        int id PK
        text username UK
        text password_hash
        text role "manager or employee"
        int employee_id "nullable"
    }
    employees {
        int id PK
        text name
        text position
        text qualifications "JSON list"
        real max_weekly_hours "greater than 0"
        int active "0 or 1"
    }
    availability {
        int employee_id PK
        int day_of_week PK "0 = Monday"
        text start_time PK
        text end_time PK
    }
    shifts {
        int id PK
        text date
        text start_time
        text end_time
        text required_qualification "nullable"
        int employee_id "nullable"
        text status "open, assigned or cancelled"
    }
    absences {
        int id PK
        int employee_id
        text date "unique per employee"
        text reason "nullable"
        text created_at
    }
    recommendations {
        int id PK
        int shift_id FK
        int employee_id
        real score
        text status
        text created_at
    }
    staffing_history {
        text record_date PK
        real workload_units
        int staff_needed
        int absences
    }
```

| Table | Owner | Purpose |
|-------|-------|---------|
| `users` | auth | Logins with hashed passwords. An employee login links to one employee record and stops working when that employee is deactivated. |
| `employees` | employees | Staff records. Deactivation sets `active = 0` and keeps the row so past shifts keep their names. |
| `availability` | employees | Weekly time slots. Overlapping slots for the same day are rejected in code. |
| `shifts` | scheduling | Shifts with an optional required qualification. `employee_id` is set only while `status = 'assigned'`. |
| `absences` | scheduling | Full-day absences, at most one per employee per date (unique index). |
| `recommendations` | scheduling | Reserved for storing suggested replacements. Recommendations are currently computed on request and not stored. |
| `staffing_history` | forecasting | One row per day of workload and staff needed, used to train the model. The seed fills it with synthetic data (TD-3). |

Only `availability` and `recommendations` declare foreign keys, and SQLite does not enforce
them unless `PRAGMA foreign_keys` is on. The services check that referenced employees and
shifts exist instead. This is tracked as TD-11 in the
[technical debt log](technical-debt.md).

## Cross-cutting concerns

- **Configuration:** `app/config.py`, read from environment variables (see `.env.example`)
- **Errors:** services raise `ValidationError` / `NotFoundError` / `ConflictError`, which
  `app/errors.py` turns into JSON 400/404/409 responses; stubs return 501
- **Security:** hashed passwords, HttpOnly and SameSite session cookies, `role_required` on
  manager routes, parameterized SQL, `esc()` for HTML output
- **Logging:** Flask's `app.logger` at INFO level. Unexpected errors are logged with their
  stack trace in `app/errors.py` and return a generic `500` message, so internal details
  never reach the client. An unreadable saved model is logged as a warning and retrained.
- **Performance:** replacement ranking loads the week's shifts and the day's absences in
  two queries instead of querying per employee; the forecast gets scheduled counts for the
  whole range in one query; the trained model is cached in memory and on disk and is
  retrained only when the history changes. Speed limits are enforced in
  `tests/test_performance.py`; results are in [quality-metrics.md](quality-metrics.md).
- **Concurrency:** absence reporting and replacement approval use `BEGIN IMMEDIATE` so
  concurrent requests cannot break scheduling rules.
- **Rate limiting:** failed logins are limited per IP and per username by Flask-Limiter
  with in-memory counters (TD-1).
