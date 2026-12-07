"""Scheduling HTTP routes. Keep these thin: parse the request, call service, return JSON."""

from datetime import date

from flask import Blueprint, abort, g, jsonify, render_template, request

from app.auth.decorators import role_required
from app.scheduling import service
from app.validation import parse_date, parse_int, require_json

bp = Blueprint("scheduling", __name__)


@bp.get("/schedule")
@role_required("manager")
def schedule_page():
    return render_template("schedule.html")


@bp.get("/api/shifts")
@role_required("manager")
def list_shifts():
    return jsonify(service.list_shifts(request.args.get("start"), request.args.get("end")))


@bp.post("/api/shifts")
@role_required("manager")
def create_shift():
    data = require_json(request.get_json(silent=True))
    return jsonify(service.create_shift(data)), 201


@bp.post("/api/shifts/<int:shift_id>/assign")
@role_required("manager")
def assign_shift(shift_id: int):
    data = require_json(request.get_json(silent=True))
    employee_id = parse_int(data.get("employee_id"), "employee_id", minimum=1)
    return jsonify(service.assign_shift(shift_id, employee_id))


@bp.post("/api/shifts/<int:shift_id>/unassign")
@role_required("manager")
def unassign_shift(shift_id: int):
    return jsonify(service.unassign_shift(shift_id))


@bp.post("/api/absences")
@role_required("manager")
def report_absence():
    data = require_json(request.get_json(silent=True))
    employee_id = parse_int(data.get("employee_id"), "employee_id", minimum=1)
    absence = service.report_absence(employee_id, data.get("date"), data.get("reason"))
    return jsonify(absence), 201


@bp.get("/api/absences")
@role_required("manager")
def list_absences():
    return jsonify(service.list_absences(request.args.get("start"), request.args.get("end")))


@bp.delete("/api/absences/<int:absence_id>")
@role_required("manager")
def cancel_absence(absence_id: int):
    return jsonify(service.cancel_absence(absence_id))


@bp.get("/api/shifts/<int:shift_id>/recommendations")
@role_required("manager")
def recommend_replacements(shift_id: int):
    limit = parse_int(request.args.get("limit", 3), "limit", minimum=1, maximum=50)
    return jsonify(service.recommend_replacements(shift_id, limit))


@bp.post("/api/shifts/<int:shift_id>/recommendations/approve")
@role_required("manager")
def approve_replacement(shift_id: int):
    data = require_json(request.get_json(silent=True))
    employee_id = parse_int(data.get("employee_id"), "employee_id", minimum=1)
    return jsonify(service.approve_replacement(shift_id, employee_id))


@bp.get("/api/my-shifts")
@role_required("employee")
def my_shifts():
    employee_id = g.user["employee_id"]
    if employee_id is None:
        abort(403, description="Ask your administrator to link your employee record")

    start_arg = request.args.get("start")
    start = parse_date(start_arg, "start") if start_arg is not None else date.today()
    days = parse_int(request.args.get("days", 7), "days", minimum=1, maximum=31)
    return jsonify(service.list_employee_shifts(employee_id, start, days))
