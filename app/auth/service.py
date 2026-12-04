"""User accounts. Passwords are stored only as salted hashes (werkzeug / scrypt)."""

import sqlite3

from werkzeug.security import check_password_hash, generate_password_hash

from app.db import get_db
from app.employees import service as employees
from app.errors import NotFoundError, ValidationError
from app.validation import parse_int

ROLES = ("manager", "employee")
MIN_PASSWORD_LENGTH = 8
MAX_EMPLOYEE_ID = 2**63 - 1  # largest integer SQLite can store


def _validate_employee_link(value) -> int:
    """Return the id of an active employee, or raise ValidationError.

    Accounts linked to a missing or inactive employee can never log in.
    """
    employee_id = parse_int(value, "employee_id", minimum=1, maximum=MAX_EMPLOYEE_ID)
    try:
        employee = employees.get_employee(employee_id)
    except NotFoundError as exc:
        raise ValidationError(f"Employee {employee_id} does not exist") from exc
    if not employee["active"]:
        raise ValidationError(f"Employee {employee_id} is inactive")
    return employee_id


def create_user(username: str, password: str, role: str, employee_id: int | None = None) -> dict:
    username = (username or "").strip()
    if not username:
        raise ValidationError("username is required")
    if role not in ROLES:
        raise ValidationError(f"role must be one of: {', '.join(ROLES)}")
    if len(password or "") < MIN_PASSWORD_LENGTH:
        raise ValidationError(f"password must be at least {MIN_PASSWORD_LENGTH} characters")
    if employee_id is not None:
        employee_id = _validate_employee_link(employee_id)

    db = get_db()
    try:
        cur = db.execute(
            "INSERT INTO users (username, password_hash, role, employee_id) VALUES (?, ?, ?, ?)",
            (username, generate_password_hash(password), role, employee_id),
        )
        db.commit()
    except sqlite3.IntegrityError as exc:
        raise ValidationError("username already exists") from exc
    return {"id": cur.lastrowid, "username": username, "role": role, "employee_id": employee_id}


def authenticate(username: str, password: str) -> sqlite3.Row | None:
    user = get_db().execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    if user is None or not check_password_hash(user["password_hash"], password):
        return None
    if get_user(user["id"]) is None:
        return None
    return user


def get_user(user_id: int) -> sqlite3.Row | None:
    """Return a user whose linked employee record is active, if linked."""
    return (
        get_db()
        .execute(
            """
            SELECT id, username, role, employee_id
            FROM users
            WHERE id = ?
              AND (
                  employee_id IS NULL
                  OR EXISTS (
                      SELECT 1
                      FROM employees
                      WHERE employees.id = users.employee_id
                        AND employees.active = 1
                  )
              )
            """,
            (user_id,),
        )
        .fetchone()
    )
