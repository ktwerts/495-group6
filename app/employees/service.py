"""Employee business logic and data access.

Owner: Interface Designer

Other modules (scheduling, forecasting) should call functions in this file instead of
querying the employee tables directly. Agree on these signatures with the team, then
document them in docs/architecture.md.

Tips:
- Get a connection with get_db() and always use ? placeholders in SQL.
- Raise ValidationError for bad input and NotFoundError for missing records
  (app/errors.py turns them into 400 / 404 JSON responses).
- Delete each `raise NotImplementedError` as you implement the function.
"""

import json
import math
from collections import defaultdict

from app.db import get_db
from app.errors import ConflictError, NotFoundError, ValidationError
from app.validation import parse_qualifications, parse_time


def list_employees(include_inactive: bool = False) -> list[dict]:
    """Return employee records, defaulting to active employees only."""
    rows = (
        get_db()
        .execute(
            """
        SELECT id, name, position, qualifications, max_weekly_hours, active
        FROM employees
        WHERE active = 1 OR ? = 1
        ORDER BY id
        """,
            (include_inactive,),
        )
        .fetchall()
    )
    availability_by_employee = defaultdict(list)
    # Only load slots for the employees returned, not the whole table.
    slots = get_db().execute(
        """
        SELECT a.employee_id, a.day_of_week, a.start_time, a.end_time
        FROM availability AS a
        JOIN employees AS e ON e.id = a.employee_id
        WHERE e.active = 1 OR ? = 1
        ORDER BY a.employee_id, a.day_of_week, a.start_time, a.end_time
        """,
        (include_inactive,),
    )
    for row in slots:
        slot = dict(row)
        employee_id = slot.pop("employee_id")
        availability_by_employee[employee_id].append(slot)
    employees = []
    for row in rows:
        employee = dict(row)
        employee["qualifications"] = json.loads(employee["qualifications"])
        employee["availability"] = availability_by_employee[employee["id"]]
        employees.append(employee)

    return employees


def get_employee(employee_id: int) -> dict:
    """Return an employee, including inactive records, or raise NotFoundError."""
    row = (
        get_db()
        .execute(
            """
        SELECT id, name, position, qualifications, max_weekly_hours, active
        FROM employees
        WHERE id = ?
        """,
            (employee_id,),
        )
        .fetchone()
    )

    if row is None:
        raise NotFoundError(f"Employee {employee_id} not found")

    employee = dict(row)
    employee["qualifications"] = json.loads(employee["qualifications"])
    employee["availability"] = get_availability(employee_id)
    return employee


def validate_weekly_hours(value) -> float:
    """Validate an employee's maximum weekly hours."""
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        or not 0 < value <= 168
    ):
        raise ValidationError(
            "max_weekly_hours must be a finite number greater than 0 and at most 168"
        )
    return float(value)


def validate_employee_details(data: dict) -> dict:
    """Validate and trim an employee's name and position."""
    fields = {}
    for field in ("name", "position"):
        value = data.get(field)
        value = value.strip() if isinstance(value, str) else ""
        if not value:
            raise ValidationError(f"{field} must be a non-empty string")
        if len(value) > 100:
            raise ValidationError(f"{field} must be at most 100 characters")
        fields[field] = value
    return fields


def create_employee(data: dict) -> dict:
    """Create an active employee from a name and position."""
    fields = validate_employee_details(data)

    max_weekly_hours = validate_weekly_hours(data.get("max_weekly_hours", 40))
    qualifications = parse_qualifications(data.get("qualifications"))
    db = get_db()
    cursor = db.execute(
        """
        INSERT INTO employees (name, position, qualifications, max_weekly_hours)
        VALUES (?, ?, ?, ?)
        """,
        (
            fields["name"],
            fields["position"],
            json.dumps(qualifications),
            max_weekly_hours,
        ),
    )
    db.commit()

    return {
        "id": cursor.lastrowid,
        **fields,
        "qualifications": qualifications,
        "max_weekly_hours": max_weekly_hours,
        "availability": [],
        "active": 1,
    }


def update_employee_details(employee_id: int, data: dict) -> dict:
    """Update an employee's name and position."""
    fields = validate_employee_details(data)
    db = get_db()

    with db:
        result = db.execute(
            "UPDATE employees SET name = ?, position = ? WHERE id = ?",
            (fields["name"], fields["position"], employee_id),
        )
        if result.rowcount == 0:
            raise NotFoundError(f"Employee {employee_id} not found")

    return {"id": employee_id, **fields}


def deactivate_employee(employee_id: int) -> dict:
    """Deactivate an employee while preserving their record."""
    db = get_db()

    result = db.execute(
        "UPDATE employees SET active = 0 WHERE id = ?",
        (employee_id,),
    )
    if result.rowcount == 0:
        raise NotFoundError(f"Employee {employee_id} not found")

    return {"id": employee_id, "active": 0}


def update_weekly_hours(employee_id: int, data: dict) -> dict:
    """Update an employee's weekly-hour limit."""
    max_weekly_hours = validate_weekly_hours(data.get("max_weekly_hours"))
    db = get_db()

    with db:
        result = db.execute(
            "UPDATE employees SET max_weekly_hours = ? WHERE id = ?",
            (max_weekly_hours, employee_id),
        )
        if result.rowcount == 0:
            raise NotFoundError(f"Employee {employee_id} not found")

    return {"id": employee_id, "max_weekly_hours": max_weekly_hours}


def validate_qualifications(value) -> list[str]:
    """Validate and normalize qualifications supplied for an update."""
    if not isinstance(value, (list, str)):
        raise ValidationError("qualifications must be a list or comma-separated string")
    return parse_qualifications(value)


def update_qualifications(employee_id: int, data: dict) -> dict:
    """Replace an employee's qualifications with a normalized list."""
    qualifications = validate_qualifications(data.get("qualifications"))
    db = get_db()

    with db:
        result = db.execute(
            "UPDATE employees SET qualifications = ? WHERE id = ?",
            (json.dumps(qualifications), employee_id),
        )
        if result.rowcount == 0:
            raise NotFoundError(f"Employee {employee_id} not found")

    return {"id": employee_id, "qualifications": qualifications}


def get_availability(employee_id: int) -> list[dict]:
    """Return the employee's recorded weekly availability slots."""
    rows = get_db().execute(
        """
        SELECT day_of_week, start_time, end_time
        FROM availability
        WHERE employee_id = ?
        ORDER BY day_of_week, start_time, end_time
        """,
        (employee_id,),
    )
    return [dict(row) for row in rows]


def add_availability(employee_id: int, data: dict) -> dict:
    """Record one recurring weekly availability slot."""
    day = data.get("day_of_week")
    if type(day) is not int or not 0 <= day <= 6:
        raise ValidationError("day_of_week must be an integer from 0 to 6")

    start = parse_time(data.get("start_time"), "start_time")
    end = parse_time(data.get("end_time"), "end_time")
    if end <= start:
        raise ValidationError("end_time must be after start_time")
    db = get_db()
    employee = db.execute("SELECT id FROM employees WHERE id = ?", (employee_id,)).fetchone()
    if employee is None:
        raise NotFoundError(f"Employee {employee_id} not found")
    result = db.execute(
        """
        INSERT INTO availability (employee_id, day_of_week, start_time, end_time)
        SELECT :employee_id, :day, :start, :end
        WHERE NOT EXISTS (
            SELECT 1
            FROM availability
            WHERE employee_id = :employee_id
              AND day_of_week = :day
              AND start_time < :end
              AND end_time > :start
        )
        """,
        {"employee_id": employee_id, "day": day, "start": start, "end": end},
    )
    if result.rowcount == 0:
        raise ConflictError("This availability slot overlaps an existing slot")

    db.commit()
    return {"day_of_week": day, "start_time": start, "end_time": end}


def validate_availability_slot(data: dict) -> dict:
    """Normalize the weekday and times identifying an availability slot."""
    day = data.get("day_of_week")
    if type(day) is not int or not 0 <= day <= 6:
        raise ValidationError("day_of_week must be an integer from 0 to 6")

    start = parse_time(data.get("start_time"), "start_time")
    end = parse_time(data.get("end_time"), "end_time")
    if end <= start:
        raise ValidationError("end_time must be after start_time")

    return {"day_of_week": day, "start_time": start, "end_time": end}


def remove_availability(employee_id: int, data: dict) -> None:
    """Remove one employee availability slot identified by weekday and times."""
    slot = validate_availability_slot(data)

    start = parse_time(data.get("start_time"), "start_time")
    end = parse_time(data.get("end_time"), "end_time")
    if end <= start:
        raise ValidationError("end_time must be after start_time")

    db = get_db()
    with db:
        result = db.execute(
            """
            DELETE FROM availability
            WHERE employee_id = ? AND day_of_week = ?
              AND start_time = ? AND end_time = ?
            """,
            (employee_id, slot["day_of_week"], slot["start_time"], slot["end_time"]),
        )
        if result.rowcount == 0:
            raise NotFoundError("Employee availability slot not found")
