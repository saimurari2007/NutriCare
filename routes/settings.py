import json
from flask import Blueprint, Response, flash, redirect, render_template, request, url_for
from database.db import get_db
from models.settings_model import (
    export_backup_payload,
    get_settings_dict,
    reset_to_demo_dataset,
    restore_backup_payload,
    save_settings,
)

settings_bp = Blueprint("settings", __name__, url_prefix="/settings")


@settings_bp.route("/", methods=["GET", "POST"])
def index():
    db = get_db()
    current = get_settings_dict(db)
    form_errors = {}

    if request.method == "POST":
        ok, form_errors = save_settings(db, request.form)
        if ok:
            flash("Workspace preferences saved.", "success")
            return redirect(url_for("settings.index"))
        current = dict(current)
        current.update(
            {
                "centre_name": request.form.get("centre_name", current["centre_name"]),
                "centre_code": request.form.get("centre_code", current["centre_code"]),
                "default_unit": request.form.get("default_unit", current["default_unit"]),
                "date_format": request.form.get("date_format", current["date_format"]),
                "language_preference": request.form.get("language_preference", current["language_preference"]),
                "records_per_page": request.form.get("records_per_page", current["records_per_page"]),
                "low_stock_banner": "true" if request.form.get("low_stock_banner") else "false",
            }
        )

    return render_template(
        "settings.html",
        active_nav="settings",
        settings_form=current,
        form_errors=form_errors,
    )


@settings_bp.route("/backup.json")
def download_backup():
    db = get_db()
    payload = export_backup_payload(db)
    return Response(
        json.dumps(payload, indent=2, ensure_ascii=False),
        mimetype="application/json; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=nutricare_backup.json"},
    )


@settings_bp.route("/restore", methods=["POST"])
def restore_backup():
    db = get_db()
    uploaded = request.files.get("backup_file")
    if not uploaded or not uploaded.filename:
        flash("Select a NutriCare JSON backup file before restoring.", "error")
        return redirect(url_for("settings.index"))

    try:
        raw_text = uploaded.read().decode("utf-8")
        payload = json.loads(raw_text)
    except Exception:
        flash("Could not parse the uploaded file as valid UTF-8 JSON.", "error")
        return redirect(url_for("settings.index"))

    ok, msg = restore_backup_payload(db, payload)
    flash(msg, "success" if ok else "error")
    return redirect(url_for("settings.index"))


@settings_bp.route("/reset-demo", methods=["POST"])
def reset_demo():
    db = get_db()
    reset_to_demo_dataset(db)
    flash("Workspace reset to the fictional demonstration dataset.", "success")
    return redirect(url_for("settings.index"))
