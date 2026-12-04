"""Employees HTTP routes. Keep these thin: parse the request, call service, return JSON."""

from flask import Blueprint, jsonify, render_template, request

from app.auth.decorators import role_required
from app.db import get_db
from app.employees import service
from app.errors import NotFoundError
from app.scheduling import service as scheduling
from app.validation import require_json

bp = Blueprint("employees", __name__)


@bp.get("/employees")
@role_required("manager")
def employees_page():
    return render_template("employees.html")


@bp.get("/api/employees")
@role_required("manager")
def list_employees():
    return jsonify(service.list_employees())


@bp.post("/api/employees")
@role_required("manager")
def create_employee():
    data = require_json(request.get_json(silent=True))
    return jsonify(service.create_employee(data)), 201


@bp.post("/api/employees/<int:employee_id>/availability")
@role_required("manager")
def add_availability(employee_id: int):
    data = require_json(request.get_json(silent=True))
    return jsonify(service.add_availability(employee_id, data)), 201


@bp.patch("/api/employees/<int:employee_id>/weekly-hours")
@role_required("manager")
def update_weekly_hours(employee_id: int):
    data = require_json(request.get_json(silent=True))
    proposed_limit = service.validate_weekly_hours(data.get("max_weekly_hours"))

    db = get_db()
    with db:
        db.execute("BEGIN IMMEDIATE")
        scheduling.validate_weekly_hour_limit(employee_id, proposed_limit)
        employee = service.update_weekly_hours(employee_id, data)

    return jsonify(employee)


@bp.delete("/api/employees/<int:employee_id>/availability")
@role_required("manager")
def remove_availability(employee_id: int):
    data = require_json(request.get_json(silent=True))
    slot = service.validate_availability_slot(data)
    db = get_db()
    with db:
        db.execute("BEGIN IMMEDIATE")
        existing = service.get_availability(employee_id)
        if slot not in existing:
            raise NotFoundError("Employee availability slot not found")
        remaining = [item for item in existing if item != slot]
        scheduling.validate_availability_change(employee_id, remaining)
        service.remove_availability(employee_id, slot)
    return "", 204


@bp.patch("/api/employees/<int:employee_id>/qualifications")
@role_required("manager")
def update_qualifications(employee_id: int):
    data = require_json(request.get_json(silent=True))
    qualifications = service.validate_qualifications(data.get("qualifications"))
    db = get_db()
    with db:
        db.execute("BEGIN IMMEDIATE")
        scheduling.validate_qualification_change(employee_id, qualifications)
        employee = service.update_qualifications(employee_id, data)
    return jsonify(employee)


@bp.patch("/api/employees/<int:employee_id>/details")
@role_required("manager")
def update_employee_details(employee_id: int):
    data = require_json(request.get_json(silent=True))
    return jsonify(service.update_employee_details(employee_id, data))


@bp.post("/api/employees/<int:employee_id>/deactivate")
@role_required("manager")
def deactivate_employee(employee_id: int):
    db = get_db()
    with db:
        db.execute("BEGIN IMMEDIATE")
        scheduling.validate_employee_deactivation(employee_id)
        employee = service.deactivate_employee(employee_id)

    return jsonify(employee)


# TODO(Interface Designer): Implement retrieval of a single employee if needed.
