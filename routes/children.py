from datetime import date
from flask import Blueprint, flash, redirect, render_template, request, url_for
from database.db import get_db
from models.child_model import (
    VALID_SEX_OPTIONS,
    create_child,
    delete_child,
    get_child_by_id,
    list_children,
    update_child,
    validate_child_payload,
)
from models.growth_model import list_growth_records
from models.settings_model import get_settings_dict

children_bp = Blueprint("children", __name__, url_prefix="/children")


@children_bp.route("/", methods=["GET", "POST"])
def list_view():
    db = get_db()
    search = (request.args.get("q") or "").strip()
    sex_filter = (request.args.get("sex") or "").strip()
    bracket_filter = (request.args.get("bracket") or "").strip()

    form_data = {
        "full_name": "",
        "dob": "",
        "sex": "",
        "caregiver_name": "",
        "caregiver_relation": "Parent / Guardian",
        "contact_phone": "",
        "notes": "",
    }
    form_errors = {}
    open_modal = request.args.get("new") == "1"
    edit_child_id = None

    if request.method == "POST":
        action = request.form.get("action") or "create"
        form_data = {
            "full_name": request.form.get("full_name", ""),
            "dob": request.form.get("dob", ""),
            "sex": request.form.get("sex", ""),
            "caregiver_name": request.form.get("caregiver_name", ""),
            "caregiver_relation": request.form.get("caregiver_relation", "Parent / Guardian"),
            "contact_phone": request.form.get("contact_phone", ""),
            "notes": request.form.get("notes", ""),
        }
        cleaned, form_errors = validate_child_payload(form_data)

        if action == "update":
            cid_raw = request.form.get("child_id", "")
            if not cid_raw.isdigit():
                flash("Invalid child identifier.", "error")
                return redirect(url_for("children.list_view"))
            edit_child_id = int(cid_raw)
            if not form_errors:
                if update_child(db, edit_child_id, cleaned):
                    flash(f"Updated child profile for {cleaned['full_name']}.", "success")
                    return redirect(url_for("children.list_view"))
                flash("Child record not found.", "error")
                return redirect(url_for("children.list_view"))
            open_modal = True
        else:
            if not form_errors:
                new_id = create_child(db, cleaned)
                flash(f"Registered {cleaned['full_name']} successfully.", "success")
                return redirect(url_for("children.detail_view", child_id=new_id))
            open_modal = True

    all_children = list_children(db, search=search, sex_filter=sex_filter, bracket_filter=bracket_filter)
    per_page = int(get_settings_dict(db).get("records_per_page", "12") or 12)
    page = max(1, request.args.get("page", 1, type=int))
    total_count = len(all_children)
    total_pages = max(1, (total_count + per_page - 1) // per_page)
    page = min(page, total_pages)
    children = all_children[(page - 1) * per_page : page * per_page]

    return render_template(
        "children.html",
        active_nav="children",
        children=children,
        total_children_count=total_count,
        page=page,
        total_pages=total_pages,
        search=search,
        sex_filter=sex_filter,
        bracket_filter=bracket_filter,
        sex_options=VALID_SEX_OPTIONS,
        form_data=form_data,
        form_errors=form_errors,
        open_modal=open_modal,
        edit_child_id=edit_child_id,
        today_iso=date.today().isoformat(),
    )


@children_bp.route("/<int:child_id>", methods=["GET", "POST"])
def detail_view(child_id: int):
    db = get_db()
    child = get_child_by_id(db, child_id)
    if not child:
        flash("Child record not found.", "error")
        return redirect(url_for("children.list_view"))

    form_data = dict(child)
    form_errors = {}
    open_edit_modal = False

    if request.method == "POST":
        form_data = {
            "full_name": request.form.get("full_name", ""),
            "dob": request.form.get("dob", ""),
            "sex": request.form.get("sex", ""),
            "caregiver_name": request.form.get("caregiver_name", ""),
            "caregiver_relation": request.form.get("caregiver_relation", "Parent / Guardian"),
            "contact_phone": request.form.get("contact_phone", ""),
            "notes": request.form.get("notes", ""),
        }
        cleaned, form_errors = validate_child_payload(form_data)
        if not form_errors:
            update_child(db, child_id, cleaned)
            flash(f"Updated profile for {cleaned['full_name']}.", "success")
            return redirect(url_for("children.detail_view", child_id=child_id))
        open_edit_modal = True

    measurements_asc = list_growth_records(db, child_id=child_id, asc=True)
    measurements_desc = list(reversed(measurements_asc))

    chart_data = {
        "dates": [m["recorded_date"] for m in measurements_asc],
        "weights": [m["weight_kg"] for m in measurements_asc],
        "heights": [m["height_cm"] for m in measurements_asc],
    }

    return render_template(
        "child_detail.html",
        active_nav="children",
        child=child,
        measurements=measurements_desc,
        chart_data=chart_data,
        sex_options=VALID_SEX_OPTIONS,
        form_data=form_data,
        form_errors=form_errors,
        open_edit_modal=open_edit_modal,
        today_iso=date.today().isoformat(),
    )


@children_bp.route("/<int:child_id>/delete", methods=["POST"])
def delete_view(child_id: int):
    db = get_db()
    removed = delete_child(db, child_id)
    if removed:
        flash(f"Deleted profile for {removed['full_name']} and its associated growth records.", "success")
    else:
        flash("Child record was already removed or not found.", "error")
    return redirect(url_for("children.list_view"))
