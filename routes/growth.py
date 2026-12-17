import csv
import io
from datetime import date
from flask import Blueprint, Response, flash, redirect, render_template, request, url_for
from database.db import get_db
from models.child_model import list_children
from models.growth_model import (
    create_growth_record,
    delete_growth_record,
    get_monthly_measurement_counts,
    list_growth_records,
    update_growth_record,
    validate_growth_payload,
)
from models.settings_model import get_settings_dict

growth_bp = Blueprint("growth", __name__, url_prefix="/growth")


@growth_bp.route("/", methods=["GET", "POST"])
def index():
    db = get_db()
    child_id_raw = (request.args.get("child_id") or "").strip()
    selected_child_id = int(child_id_raw) if child_id_raw.isdigit() else None
    date_from = (request.args.get("date_from") or "").strip()
    date_to = (request.args.get("date_to") or "").strip()

    form_data = {
        "child_id": str(selected_child_id or ""),
        "recorded_date": date.today().isoformat(),
        "weight_kg": "",
        "height_cm": "",
        "notes": "",
    }
    form_errors = {}
    open_modal = request.args.get("new") == "1"
    edit_record_id = None

    if request.method == "POST":
        action = request.form.get("action") or "create"
        form_data = {
            "child_id": request.form.get("child_id", ""),
            "recorded_date": request.form.get("recorded_date", ""),
            "weight_kg": request.form.get("weight_kg", ""),
            "height_cm": request.form.get("height_cm", ""),
            "notes": request.form.get("notes", ""),
        }
        cleaned, form_errors = validate_growth_payload(db, form_data)

        if action == "update":
            rec_id_raw = request.form.get("record_id", "")
            if not rec_id_raw.isdigit():
                flash("Invalid measurement ID.", "error")
                return redirect(url_for("growth.index"))
            edit_record_id = int(rec_id_raw)
            if not form_errors:
                if update_growth_record(db, edit_record_id, cleaned):
                    flash(f"Updated growth measurement for {cleaned['child_name']}.", "success")
                    redirect_child = request.form.get("redirect_child")
                    if redirect_child and redirect_child.isdigit():
                        return redirect(url_for("children.detail_view", child_id=int(redirect_child)))
                    return redirect(url_for("growth.index", child_id=cleaned["child_id"]))
                flash("Growth record not found.", "error")
                return redirect(url_for("growth.index"))
            open_modal = True
        else:
            if not form_errors:
                create_growth_record(db, cleaned)
                flash(f"Saved growth measurement for {cleaned['child_name']}.", "success")
                redirect_child = request.form.get("redirect_child")
                if redirect_child and redirect_child.isdigit():
                    return redirect(url_for("children.detail_view", child_id=int(redirect_child)))
                return redirect(url_for("growth.index", child_id=cleaned["child_id"]))
            open_modal = True

    children = list_children(db)
    records_desc = list_growth_records(db, child_id=selected_child_id, date_from=date_from, date_to=date_to, asc=False)
    records_asc = list(reversed(records_desc))

    selected_child = next((c for c in children if c["id"] == selected_child_id), None)

    if selected_child:
        chart_mode = "child"
        chart_data = {
            "labels": [r["recorded_date"] for r in records_asc],
            "weights": [r["weight_kg"] for r in records_asc],
            "heights": [r["height_cm"] for r in records_asc],
        }
    else:
        chart_mode = "centre"
        monthly = get_monthly_measurement_counts(db)
        chart_data = {
            "labels": [m["month_key"] for m in monthly],
            "counts": [m["total"] for m in monthly],
        }

    per_page = int(get_settings_dict(db).get("records_per_page", "12") or 12)
    page = max(1, request.args.get("page", 1, type=int))
    total_records = len(records_desc)
    total_pages = max(1, (total_records + per_page - 1) // per_page)
    page = min(page, total_pages)
    paginated_records = records_desc[(page - 1) * per_page : page * per_page]

    return render_template(
        "growth.html",
        active_nav="growth",
        children=children,
        records=paginated_records,
        total_records=total_records,
        page=page,
        total_pages=total_pages,
        selected_child=selected_child,
        selected_child_id=selected_child_id,
        date_from=date_from,
        date_to=date_to,
        chart_mode=chart_mode,
        chart_data=chart_data,
        form_data=form_data,
        form_errors=form_errors,
        open_modal=open_modal,
        edit_record_id=edit_record_id,
        today_iso=date.today().isoformat(),
    )


@growth_bp.route("/<int:record_id>/delete", methods=["POST"])
def delete_view(record_id: int):
    db = get_db()
    removed = delete_growth_record(db, record_id)
    if removed:
        flash(f"Deleted measurement from {removed['recorded_date']} for {removed['child_name']}.", "success")
    else:
        flash("Measurement record not found.", "error")
    next_url = request.form.get("next") or url_for("growth.index")
    return redirect(next_url)


@growth_bp.route("/export.csv")
def export_csv():
    db = get_db()
    child_id_raw = (request.args.get("child_id") or "").strip()
    selected_child_id = int(child_id_raw) if child_id_raw.isdigit() else None
    date_from = (request.args.get("date_from") or "").strip()
    date_to = (request.args.get("date_to") or "").strip()

    records = list_growth_records(db, child_id=selected_child_id, date_from=date_from, date_to=date_to, asc=True)

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Record ID", "Child Code", "Child Name", "Date of Birth", "Recorded Date", "Weight (kg)", "Height (cm)", "Notes"])
    for r in records:
        writer.writerow([r["id"], r["child_code"], r["child_name"], r["dob"], r["recorded_date"], r["weight_kg"], r["height_cm"], r["notes"]])

    return Response(
        output.getvalue(),
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=nutricare_growth_records.csv"},
    )
