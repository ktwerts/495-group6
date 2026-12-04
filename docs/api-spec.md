# API Specification

_Owner: Interface Designer_

Every API route lives under `/api`, accepts and returns JSON, and uses session-cookie auth
(log in first with `POST /api/auth/login`). Update this file **in the same PR** as any
endpoint change, so teammates can code against it.

## Conventions

| Convention | Format |
|------------|--------|
| Dates | `YYYY-MM-DD` |
| Times | `HH:MM` (24-hour) |
| Days of week | `0` = Monday … `6` = Sunday |
| Errors | `{"error": "message"}`, plus `"violations": [...]` on 409 |

| Status | Meaning |
|--------|---------|
| 200 / 201 | Success / created |
| 400 | Invalid input |
| 401 | Not logged in |
| 403 | Logged in but wrong role |
| 404 | Record not found |
| 409 | Breaks a scheduling rule (see `violations`) |
| 429 | Login rate limit exceeded |
| 501 | Endpoint exists but isn't implemented yet (scaffold stub) |

**Role key:** M = manager only, A = any logged-in user, P = public

## Auth (implemented: use this section as the format example)

| Method | Path | Role | Body | Returns |
|--------|------|------|------|---------|
| POST | `/api/auth/login` | P | `{username, password}` | `{id, username, role}` |
| POST | `/api/auth/logout` | P | — | `{message}` |
| GET | `/api/auth/me` | A | — | `{id, username, role, employee_id}` |
| POST | `/api/auth/users` | M | `{username, password (8+ chars), role, employee_id?}` | user |

Login has two failed-attempt limits, both set in `app/config.py`:

- `LOGIN_RATE_LIMIT` (default five per minute) per client IP.
- `LOGIN_USERNAME_RATE_LIMIT` (default 20 per hour) per submitted username,
  ignoring case and surrounding spaces, across all IPs.

Failures returning `401` consume both allowances; successful logins do not.
Once either is exhausted, further login requests return `429` with a JSON
`error` until the window expires. Clients sharing an IP share the IP allowance.
The environment variables `SHIFTWISE_LOGIN_RATE_LIMIT` and
`SHIFTWISE_LOGIN_USERNAME_RATE_LIMIT` override the limits, and
`SHIFTWISE_RATELIMIT_ENABLED=0` turns limiting off.

Alpha uses in-memory counters within one server process. Counters reset
when the process restarts. Multiple server processes require shared storage
to enforce a consistent limit.

## Employees (Interface Designer)

To create an employee, send `name` and `position` as nonblank strings.
Leading and trailing whitespace is trimmed, and each field is limited to
100 characters after trimming.

`qualifications` is optional and defaults to `[]`. It accepts a list of
qualification names or comma-separated text. Names are trimmed,
lowercased, deduplicated, and sorted.

`max_weekly_hours` is optional and defaults to 40. When supplied, it must
be a finite JSON number greater than 0 and at most 168. Fractional hours
are accepted. Booleans, strings, and null are rejected.

A successful request returns `201` with `id`, `name`, `position`, `active`,
`qualifications`, `max_weekly_hours`, and an empty `availability` array.
Invalid input returns `400`, signed-out callers receive `401`, and
signed-in employees receive `403`.

Managers can update an existing employee's weekly limit using
`PATCH /api/employees/{employee_id}/weekly-hours`. The field is required
and uses the same validation as creation. Unknown employees return `404`.

An update returns `409` if the proposed limit is below assigned hours in
the current Monday–Sunday week or any future week. Managers must adjust
the conflicting schedule first. Historical weeks do not prevent an update.
Both creation and editing require manager access.

| Method | Path | Role | Body / query | Returns | Status |
|--------|------|------|--------------|---------|--------|
| GET | `/api/employees` | M | — | List of active employees (200) | Implemented |
| POST | `/api/employees` | M | JSON with `name` and `position` | Created employee (201) | Implemented |
| POST | `/api/employees/{employee_id}/availability` | M | JSON with `day_of_week`, `start_time`, and `end_time` | Recorded slot (201) | Implemented |
| PATCH | `/api/employees/{employee_id}/weekly-hours` | M | `{max_weekly_hours}` | `{id, max_weekly_hours}` (200) | Implemented |
| DELETE | `/api/employees/{employee_id}/availability` | M | `{day_of_week, start_time, end_time}` | No content (204) | Implemented |
| PATCH | `/api/employees/{employee_id}/qualifications` | M | `{qualifications}` | `{id, qualifications}` (200) | Implemented |
| PATCH | `/api/employees/{employee_id}/details` | M | `{name, position}` | `{id, name, position}` (200) | Implemented |

To record a weekly availability slot, send `day_of_week` as an integer
from `0` (Monday) to `6` (Sunday), with `start_time` and `end_time` in
24-hour `HH:MM` format. The end time must be later than the start time
on the same day. A successful request returns `201 Created` with the
recorded slot. Invalid input returns `400`, an unknown employee returns `404`, and a slot that overlaps an existing slot for the same employee and weekday returns `409`. Back-to-back slots are allowed.

Managers can remove an exact weekly availability slot using
`DELETE /api/employees/{employee_id}/availability`. Send its weekday,
start time, and end time in a JSON object, using the same validation as
availability creation.

Successful deletion returns `204` with no response body. Invalid input
returns `400`. An unknown employee or missing slot returns `404`.

Deletion returns `409` if the remaining availability would leave an
assigned shift dated today or later uncovered. The response identifies
the affected shifts, and the slot is preserved. Managers must adjust
those assignments before removing the required availability.

Managers can replace an employee's qualification list using
`PATCH /api/employees/{employee_id}/qualifications`. The field is required
and accepts a list or comma-separated text. An empty list or empty string
clears qualifications when no protected assignment requires them.

Removing a qualification required by an assigned shift dated today or later
returns `409`, identifying affected shifts. Managers must adjust those
assignments first. Rejected edits preserve the saved qualifications.

Missing, null, or unsupported qualification values return `400`. Unknown
employees return `404`. Editing requires manager access.

Managers can update an employee's name and position using
`PATCH /api/employees/{employee_id}/details`. Both fields are required
and must be nonblank strings of at most 100 characters after trimming
leading and trailing whitespace.

A successful update returns `200` with the employee ID and normalized
name and position. Qualifications, availability, weekly-hour limits, and
active status are preserved. Invalid input returns `400`, and an unknown
employee returns `404`. Access requires a signed-in manager.

**Response for `GET /api/employees`**

A successful request returns `200 OK` and a JSON array of active employees.
If there are no active employees, it returns `[]`. A caller who is signed out
receives `401`. A signed-in employee receives `403`.


| Field | Type | Meaning |
|-------|------|---------|
| `id` | Integer | Unique employee ID |
| `name` | String | Employee's display name |
| `position` | String | Employee's job title |
| `active` | Integer | `1` if the employee is active |
| `qualifications` | Array of strings | Qualifications used to match shift requirements |
| `max_weekly_hours` | Number | Maximum hours the employee can be scheduled per week |
| `availability` | Array of objects | Recurring weekly availability slots |

Each availability slot contains `day_of_week` (integer, 0 for Monday through
6 for Sunday), `start_time` (string, `HH:MM`), and `end_time` (string, `HH:MM`).

```json
[
  {
    "id": 1,
    "name": "Sam Rivera",
    "position": "Cook",
    "active": 1,
    "qualifications": ["food safety"],
    "max_weekly_hours": 32,
    "availability": [
      {
        "day_of_week": 0,
        "start_time": "09:00",
        "end_time": "17:00"
      }
    ]
  }
]
```

Proposed scheduling behavior: `availability: []` means the employee has no
recorded availability and is ineligible for automatic replacement recommendations.

For review with Scheduling: confirm the empty-availability rule and how
qualification strings are matched.

## Scheduling (Lead Architect)

| Method | Path | Role | Body / query | Returns | Status |
|--------|------|------|--------------|---------|--------|
| GET | `/api/shifts?start=YYYY-MM-DD&end=YYYY-MM-DD` | M | `start` and `end` optional, inclusive | List of shifts, ordered by date and start time | Implemented (200) |
| POST | `/api/shifts` | M | `{date, start_time, end_time, required_qualification?}` | Created open shift | Implemented (201) |
| POST | `/api/shifts/{shift_id}/assign` | M | `{employee_id}` | Assigned shift | Implemented (200) |
| POST | `/api/shifts/{shift_id}/unassign` | M | — | Reopened shift | Implemented (200) |
| POST | `/api/absences` | M | `{employee_id, date, reason?}` | Recorded absence (201) | Implemented |
| DELETE | `/api/absences/{absence_id}` | M | — | Cancelled absence (200) | Implemented |
| GET | `/api/shifts/{shift_id}/recommendations` | M | Optional `limit`, 1–50; default 3 | Eligible replacements (200) | Implemented |
| POST | `/api/shifts/{shift_id}/recommendations/approve` | M | `{employee_id}` | Assigned shift (200) | Implemented |
| GET | `/api/my-shifts` | Employee only | Optional `start=YYYY-MM-DD`, `days=1–31` | Own assigned shifts (200) | Implemented |

`POST /api/absences` records a full-day absence for an existing employee. The date must use `YYYY-MM-DD` format. Recording the absence reopens all of that employee's assigned shifts on that date and clears their employee assignments in the same transaction. Subsequent assignment attempts for that employee on that date return `409`.

`reason` is optional text of at most 200 characters; it is trimmed, and blank means none.
A successful request returns `201` with `{id, employee_id, date, reason}`.
Invalid input returns `400`, an unknown employee returns `404`, a second absence
for the same employee and date returns `409`, and access requires a signed-in
manager (`401` or `403` otherwise).

`DELETE /api/absences/{absence_id}` removes a mistaken absence and returns it, so
the employee is eligible again that day. Shifts the absence reopened stay open
until a manager reassigns them. An unknown ID returns `404`.

Replacement recommendations require an open shift. Candidates must be active,
qualified, available for the entire shift, free of overlapping assignments and
reported absences, and within their weekly-hour limit. Results contain
`employee_id`, `name`, and `scheduled_hours`, ordered by scheduled weekly hours
and then employee ID. If nobody qualifies, the endpoint returns `[]`.
Retrieving recommendations does not assign anyone.

Approval requires a manager's explicit request and rechecks the employee's
current eligibility. Successful approval assigns the employee and updates
scheduled staffing counts. Unknown shifts or employees return `404`; invalid
input returns `400`; ineligible assignments or a shift that is no longer open
return `409`. Both endpoints require manager access.

`GET /api/my-shifts` returns assigned shifts for the employee record linked
to the authenticated account. The server derives employee identity from
the session. Supplying another employee ID does not change the results.

`start` defaults to today, and `days` defaults to 7. Results are ordered by
date, start time, and shift ID. Each item contains `id`, `date`, `start_time`,
`end_time`, `required_qualification`, `employee_id`, and `status`.
An empty range returns `[]`.

Invalid date ranges return `400`. Signed-out callers receive `401`.
Managers and employee accounts without a linked employee record receive
`403`.

### Shift object

Example response:

```json
{
  "id": 1,
  "date": "2026-11-17",
  "start_time": "09:00",
  "end_time": "17:00",
  "required_qualification": "Cashier",
  "employee_id": null,
  "status": "open"
}
```

### Creating a shift

Managers can create a shift by sending a JSON object to
`POST /api/shifts`.

Required fields:
- `date`: Date in YYYY-MM-DD format.
- `start_time`: Start time in 24-hour format.
- `end_time`: End time in 24-hour format.

Optional:
- `required_qualification`: Qualification required for the shift. Leave it out (or blank)
  for a shift anyone available can work. Matching ignores case.

The API validates the required fields and ensures the end time
comes after the start time.

Successful creation returns HTTP 201 with the new shift.
New shifts are initially open and have no assigned employee. Sending `employee_id` here
returns 400; assign the shift with the endpoint below instead.

### Assigning a shift

`POST /api/shifts/{shift_id}/assign` with `{"employee_id": 1}` runs the scheduling
constraints below. If the employee can work the shift, it returns 200 with the shift,
`employee_id` set and `status: "assigned"`. Assigned shifts are what
`count_scheduled_staff()` counts for the forecast.

If any rule is broken, nothing changes and it returns 409:

```json
{
  "error": "Sam Rivera can't work this shift",
  "violations": ["Employee is not available for the entire shift."]
}
```

`POST /api/shifts/{shift_id}/unassign` removes the employee and sets the shift back to
`open`. Both return 404 for an unknown shift or employee, and 409 for a cancelled shift.

### Error responses

- 400: Missing fields, invalid dates or times, invalid JSON, a `start` filter after `end`,
  or a missing or invalid `employee_id`.
- 404: Unknown shift or employee.
- 409: The assignment breaks a scheduling rule (see `violations`).
- 401: User is not logged in.
- 403: User does not have manager permissions.

### Scheduling constraints

Assignment validation checks:
- Employee is active.
- Employee has the required qualification.
- Employee is available for the entire shift.
- Employee does not have an overlapping shift.
- Employee has no reported absence on the shift date.
- The shift doesn't take the employee past `max_weekly_hours` for that Monday-Sunday week
  (counting their other assigned shifts).

The assignment and replacement recommendation features
are not yet fully implemented.

## Forecasting (Integration Lead)

| Method | Path | Role | Body / query | Returns | Status |
|--------|------|------|--------------|---------|--------|
| GET | `/api/forecast?start=YYYY-MM-DD&days=7` | M | `days` 1–31 (default 7, max set by `FORECAST_MAX_DAYS`); `start` defaults to today | Forecast (200) | Implemented |
| POST | `/api/forecast/train` | M | — | Model metrics (200) | Implemented |

`GET /api/forecast` trains a model automatically the first time, and again whenever the
staffing history changes. Otherwise it reuses the saved model.

```json
{
  "method": "random_forest",
  "metrics": {
    "method": "random_forest", "history_days": 180, "test_days": 36, "test_from": "2026-10-11",
    "mae": 0.518, "baseline_mae": 0.664, "beats_baseline": true
  },
  "days": [
    {
      "date": "2026-12-07", "expected_workload": 58.4,
      "predicted_staff_needed": 4, "scheduled_staff": 2, "gap": 2
    }
  ]
}
```

| Field | Meaning |
|-------|---------|
| `method` | `random_forest`, or `weekday_average` with under 28 days of history (`SHIFTWISE_FORECAST_MIN_HISTORY`) |
| `metrics` | Same object `POST /api/forecast/train` returns. The fallback includes only `method` and `history_days` |
| `expected_workload` | Average historical workload for that weekday |
| `predicted_staff_needed` | Whole number of staff, minimum 1, rounded up |
| `scheduled_staff` | Distinct employees scheduled that day, from `count_scheduled_staff()`; `null` until scheduling can report counts |
| `gap` | `predicted_staff_needed - scheduled_staff`; positive means understaffed; `null` when `scheduled_staff` is |

Errors: `400` for no staffing history (run `flask seed`), invalid history data, or a bad
`days`/`start` value. Signed-out callers get `401`, and employees get `403`.

## Other

| Method | Path | Notes |
|--------|------|-------|
| GET | `/health` | `{"status": "ok"}`, used by the CI build check |
