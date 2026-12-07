# Architecture

_Owner: Lead Architect_

> Outline to fill in as the system takes shape. Keep the diagrams current as modules change.

## Overview

ShiftWise AI is a Flask application split into modules (blueprints). Each module has a
`routes.py` (HTTP layer) and a `service.py` (business logic). Modules talk to each other only
through **service functions**, never by querying another module's tables. This follows the
**decomposition** principle from the proposal.

Starting diagram (update it as you go; GitHub renders Mermaid):

```mermaid
flowchart LR
    UI["Browser UI"] -->|JSON| R["Routes"]
    R --> A["auth"] & E["employees"] & S["scheduling"] & F["forecasting (AI)"]
    S -->|"get_availability()"| E
    F -->|"count_scheduled_staff()"| S
    A & E & S & F --> DB[("SQLite")]
```

## Module responsibilities

| Module | Owns tables | Depends on | Functions other modules call |
|--------|-------------|------------|------------------------------|
| auth | `users` | employees (`get_employee`) | `login_required`, `role_required`, `create_user` |
| employees | `employees`, `availability` | — at the service layer | `list_employees()`, `get_employee()`, `get_availability()` |
| scheduling | _TODO_ | employees | _TODO_ |
| forecasting | `staffing_history` | scheduling (`count_scheduled_staff`) | None yet; exposes `forecast()` and `train_model()` to its own routes |

Keep dependencies one-directional (forecasting → scheduling → employees) to avoid circular
imports.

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

_TODO: add a sequence diagram for each main workflow._

- Unexpected absence → shift opens → replacements ranked → manager approves
- Staffing forecast → compare with the schedule → show understaffed days

## Data model

_TODO: describe each table once it's added to [app/schema.sql](../app/schema.sql), ideally as
a Mermaid `erDiagram`._

## Cross-cutting concerns

- **Configuration:** `app/config.py`, read from environment variables (see `.env.example`)
- **Errors:** services raise `ValidationError` / `NotFoundError` / `ConflictError`, which
  `app/errors.py` turns into JSON 400/404/409 responses; stubs return 501
- **Security:** hashed passwords, HttpOnly and SameSite session cookies, `role_required` on
  manager routes, parameterized SQL, `esc()` for HTML output
- _TODO: logging, performance decisions, anything else the team decides_
