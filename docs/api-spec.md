# API Specification

_Owner: Interface Designer_

## Conventions

ShiftWise AI uses session-cookie authentication. Sign in with
`POST /api/auth/login` and include the session cookie on subsequent requests.
Send JSON request bodies with `Content-Type: application/json`. A dash in an
endpoint table indicates that the request does not need a body or query parameter.

| Convention | Format |
|---|---|
| Dates | `YYYY-MM-DD` |
| Times | `HH:MM` in 24-hour format |
| Weekdays | `0` for Monday through `6` for Sunday |
| Weekly scheduling limits | Monday through Sunday |

| Status | Meaning |
|---|---|
| `200 OK` | Request succeeded |
| `201 Created` | Record created |
| `204 No Content` | Request succeeded with an empty response body |
| `400 Bad Request` | Invalid input |
| `401 Unauthorized` | Authentication required or login credentials rejected |
| `403 Forbidden` | Signed-in user lacks the required role |
| `404 Not Found` | Requested record does not exist |
| `409 Conflict` | Request conflicts with a scheduling rule or existing record |
| `429 Too Many Requests` | Login rate limit exceeded |

API errors include an `error` message. Conflict responses include a
`violations` array, which can be empty when the message describes the conflict.

Update this specification in the same pull request as any API contract change.

## Authentication

| Method | Path | Access | Body | Success response |
|---|---|---|---|---|
| POST | `/api/auth/login` | Public | `{username, password}` | `200` with `{id, username, role}` and a session cookie |
| POST | `/api/auth/logout` | Public | — | `200` with `{message}` and the session cleared |
| GET | `/api/auth/me` | Signed-in user | — | `200` with `{id, username, role, employee_id}` |
| POST | `/api/auth/users` | Manager | `{username, password, role, employee_id?}` | `201` with `{id, username, role, employee_id}` |

New user accounts require a unique username, a password of at least eight
characters, and a role of `manager` or `employee`. `employee_id` is optional.
If supplied, it must be the ID of an active employee. Otherwise, the API
returns `400`.

By default, login allows five failed attempts per minute per client IP and
20 per hour per submitted username across all IPs. The username counter
ignores case and surrounding whitespace. Only failed logins that return `401`
count toward these limits. Further requests receive `429` when either limit
is exhausted.

Set `SHIFTWISE_LOGIN_RATE_LIMIT` and `SHIFTWISE_LOGIN_USERNAME_RATE_LIMIT`
to override the limits. Set `SHIFTWISE_RATELIMIT_ENABLED=0` to disable them.
Counters are stored in memory per server process and reset on restart.

## Employees

_Owner: Interface Designer_

All employee endpoints require manager access.

| Method | Path | Body | Success response |
|---|---|---|---|
| GET | `/api/employees` | — | `200` with an array of active employees |
| POST | `/api/employees` | `{name, position, qualifications?, max_weekly_hours?}` | `201` with the created employee |
| PATCH | `/api/employees/{employee_id}/weekly-hours` | `{max_weekly_hours}` | `200` with `{id, max_weekly_hours}` |
| PATCH | `/api/employees/{employee_id}/qualifications` | `{qualifications}` | `200` with `{id, qualifications}` |
| PATCH | `/api/employees/{employee_id}/details` | `{name, position}` | `200` with `{id, name, position}` |
| POST | `/api/employees/{employee_id}/availability` | `{day_of_week, start_time, end_time}` | `201` with the recorded slot |
| DELETE | `/api/employees/{employee_id}/availability` | `{day_of_week, start_time, end_time}` | `204` |
| POST | `/api/employees/{employee_id}/deactivate` | — | `200` with `{id, active}` where `active` is `0` |

### List and create employees

`GET /api/employees` returns active employees ordered by ID. It returns `[]`
when there are no active employees. Each employee includes their recurring
weekly availability.

```json
[
  {
    "id": 1,
    "name": "Sam Rivera",
    "position": "Cook",
    "qualifications": ["food safety"],
    "max_weekly_hours": 32,
    "active": 1,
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

`POST /api/employees` requires nonblank `name` and `position` strings. Each
field is trimmed and limited to 100 characters. `qualifications` accepts a
list of qualification names or comma-separated text. The API trims,
lowercases, deduplicates, and sorts the names. The default is `[]`.

`max_weekly_hours` defaults to `40`. Supply a finite JSON number greater
than `0` and at most `168`. Fractional hours are accepted. The created
employee starts with `active: 1` and `availability: []`.

### Edit employee details

- **Name and position.** Supply both fields using the same validation as
  creation. Qualifications, availability, the weekly-hour limit, and active
  status are preserved.
- **Weekly hours.** Supply `max_weekly_hours` using the same validation as
  creation. The API returns `409` if the new limit is below assigned hours
  in the current Monday–Sunday week or any future week. The response
  identifies the first conflicting week.
- **Qualifications.** Supply the complete replacement list as an array or
  comma-separated text. Use `[]` or `""` to clear it. A missing or `null`
  value returns `400`. Removing a qualification required by an assigned
  shift dated today or later returns `409`.
- **Add availability.** Supply a weekday integer and start and end times on
  the same day. The end time must be later than the start time. Overlapping
  slots for the same weekday return `409`. Back-to-back slots are allowed.
- **Remove availability.** Supply the exact weekday, start time, and end
  time of the saved slot. A missing slot returns `404`. The API returns `409`
  if removing the slot would leave an assigned shift dated today or later
  without a remaining slot that covers the entire shift.

For these edits, invalid input returns `400` and an unknown employee returns
`404`. When an edit conflicts with existing assignments, adjust the
affected schedule before retrying. A rejected edit preserves the saved data.

### Deactivate an employee

Send `POST /api/employees/{employee_id}/deactivate` with an empty request body.
A successful response looks like this.

```json
{"id": 1, "active": 0}
```

An assigned shift dated today or later blocks deactivation. The API returns
`409` and lists the affected shifts in `violations`. The employee remains
active until a manager reassigns or unassigns those shifts and retries.
An unknown employee ID returns `404`.

Deactivation preserves the employee record and past assignments.
`GET /api/employees` excludes the employee after deactivation. Inactive
employees are ineligible for new assignments and replacement recommendations.
Historical shift rows still include the employee's name in `GET /api/shifts`.

Deactivation also blocks authentication for accounts linked to the inactive
employee record. New login attempts return the generic `401` credentials
error. Existing authenticated sessions are cleared on their next request,
and protected endpoints return `401`.

## Scheduling

_Owner: Lead Architect_

Shift management, absence reporting, and replacement management require
manager access. Employee self-service endpoints enforce employee-specific
access.

| Method | Path | Body or query | Success response |
|---|---|---|---|
| GET | `/api/shifts` | Optional `start` and `end` dates | `200` with an array of shift rows |
| POST | `/api/shifts` | `{date, start_time, end_time, required_qualification?}` | `201` with the created shift |
| POST | `/api/shifts/{shift_id}/assign` | `{employee_id}` | `200` with the assigned shift |
| POST | `/api/shifts/{shift_id}/unassign` | — | `200` with the reopened shift |
| GET | `/api/absences` | Required `start` and `end` dates | `200` with an array of absences |
| POST | `/api/absences` | `{employee_id, date, reason?}` | `201` with the recorded absence |
| DELETE | `/api/absences/{absence_id}` | — | `200` with the removed absence |
| GET | `/api/shifts/{shift_id}/recommendations` | Optional `limit`, from `1` to `50`, default `3` | `200` with an array of candidates |
| POST | `/api/shifts/{shift_id}/recommendations/approve` | `{employee_id}` | `200` with the assigned shift |
| GET | `/api/my-shifts` | Optional `start` date and `days`, from `1` to `31`, default `7` | `200` with the signed-in employee's assigned shifts |

### List shifts

`start` and `end` are inclusive and can be supplied independently. The API
returns `400` for an invalid date or a start date after the end date.
Results are ordered by date, start time, and shift ID.

Each list item includes `employee_name`, which is the current display name
of the assigned employee, including on historical shifts assigned to
deactivated employees. The value is `null` when there is no matching employee
record. This field belongs to the `GET /api/shifts` response. Shift creation,
assignment, unassignment, and replacement approval return the stored shift fields.

```json
[
  {
    "id": 12,
    "date": "2026-11-17",
    "start_time": "09:00",
    "end_time": "17:00",
    "required_qualification": "food safety",
    "employee_id": 1,
    "employee_name": "Sam Rivera",
    "status": "assigned"
  }
]
```

### Create, assign, and unassign shifts

Create a shift with its date, start time, and end time. The end time must
be later than the start time. Omit `required_qualification` or send a blank
value to create a shift with no qualification requirement. A new shift has
`status: "open"` and `employee_id: null`. Supplying a non-null `employee_id`
during creation returns `400`.

Assign an employee with `POST /api/shifts/{shift_id}/assign`. A successful
assignment sets the employee ID and `status: "assigned"`. Eligibility requires
an active employee who meets all of these conditions.

- Holds the required qualification, matched without regard to case.
- Has a recorded availability slot covering the entire shift.
- Has no overlapping assignment or reported absence on the shift date.
- Stays within the weekly-hour limit after adding the shift to their other
  assigned shifts that week.

Invalid input returns `400`. An unknown shift or employee returns `404`.
A cancelled shift or an ineligible assignment returns `409`.

```json
{
  "error": "Sam Rivera can't work this shift",
  "violations": ["Employee is not available for the entire shift."]
}
```

Unassigning clears `employee_id` and sets `status: "open"`. An unknown shift
returns `404`, and a cancelled shift returns `409`.

### List, report, and cancel absences

`GET /api/absences?start=YYYY-MM-DD&end=YYYY-MM-DD` lists absences in an
inclusive date range, ordered by date and ID. Both dates are required. A
missing or invalid date, or a start date after the end date, returns `400`.
Each item is `{id, employee_id, employee_name, date, reason}`, where
`employee_name` is the employee's current name, including deactivated
employees, or `null` when there is no matching record.

`POST /api/absences` records a full-day absence for an existing employee.
In the same transaction, it reopens that employee's assigned shifts for
the date and clears their employee IDs. Later attempts to assign that
employee to a shift on that date return `409`.

The optional `reason` is trimmed and limited to 200 characters. A blank
or omitted reason is stored as `null`. Both absence endpoints return
`{id, employee_id, date, reason}` on success. Invalid input returns `400`,
an unknown employee or absence returns `404`, and a duplicate absence for
the same employee and date returns `409`.

Cancelling an absence removes it from eligibility checks. Shifts reopened
by the absence stay open until a manager assigns them.

### Recommend and approve replacements

Recommendations are available for open shifts. The API applies the same
eligibility rules as manual assignment and returns up to `limit` candidates.
Each candidate includes `employee_id`, `name`, and `scheduled_hours` for
the shift's Monday–Sunday week. Results are ordered by scheduled hours,
then employee ID. If nobody qualifies, the response is `[]`.

To assign a replacement, send the selected `employee_id` to the approval
endpoint. Approval rechecks that the shift is open and the employee is
still eligible. A successful approval assigns the employee and updates
scheduled staffing counts. Invalid input returns `400`, an unknown shift
or employee returns `404`, and an ineligible employee or a shift that
has closed returns `409`. Requesting recommendations for a shift that
is no longer open also returns `409`.

### View your own shifts

`GET /api/my-shifts` requires the employee role. It returns assigned shifts
for the employee record linked to the authenticated account. The server
derives employee identity from the session. Supplying another employee ID
does not change the results.

`start` defaults to today. Results are ordered by date, start time, and
shift ID. Each item contains `id`, `date`, `start_time`, `end_time`,
`required_qualification`, `employee_id`, and `status`. An empty range
returns `[]`.

Invalid date ranges return `400`. Signed-out callers receive `401`. Managers
and employee accounts without a linked employee record receive `403`.

## Forecasting

_Owner: Integration Lead_

Both forecast endpoints require manager access.

| Method | Path | Body or query | Success response |
|---|---|---|---|
| GET | `/api/forecast` | Optional `start` and `days` | `200` with `{method, metrics, days}` |
| POST | `/api/forecast/train` | — | `200` with model metrics |

`start` defaults to today. `days` defaults to `7` and accepts values from
`1` through `FORECAST_MAX_DAYS`, which defaults to `31`. The forecast
trains a model automatically when the cached or saved model cannot be reused.
`POST /api/forecast/train` retrains on the available staffing history.

`method` is `random_forest` or `weekday_average`. The weekday-average
fallback is used when the history is below `SHIFTWISE_FORECAST_MIN_HISTORY`,
which defaults to 28 days. Its metrics include `method` and `history_days`.

```json
{
  "method": "random_forest",
  "metrics": {
    "method": "random_forest",
    "history_days": 180,
    "test_days": 36,
    "test_from": "2026-10-11",
    "mae": 0.518,
    "baseline_mae": 0.664,
    "beats_baseline": true
  },
  "days": [
    {
      "date": "2026-12-07",
      "expected_workload": 58.4,
      "predicted_staff_needed": 4,
      "scheduled_staff": 2,
      "gap": 2
    }
  ]
}
```

| Day field | Meaning |
|---|---|
| `date` | Forecast date |
| `expected_workload` | Average historical workload for that weekday |
| `predicted_staff_needed` | Predicted staffing rounded up to a whole number, with a minimum of `1` |
| `scheduled_staff` | Number of distinct employees with assigned shifts on that date |
| `gap` | Predicted staff needed minus scheduled staff. A positive value indicates understaffing. |

If scheduling cannot supply counts, `scheduled_staff` and `gap` are
`null`. Invalid query parameters, missing staffing history, or invalid
history data return `400`.

## Health check

`GET /health` is public and returns `200` with `{"status": "ok"}`.
The CI build check uses this endpoint.
