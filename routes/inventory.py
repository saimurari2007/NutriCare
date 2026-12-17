from flask import Blueprint, flash, redirect, render_template, request, url_for
from database.db import get_db
from models.inventory_model import (
    INVENTORY_CATEGORIES,
    VALID_UNITS,
    adjust_inventory_stock,
    create_inventory_item,
    delete_inventory_item,
    get_category_summaries,
    list_inventory_items,
    list_inventory_logs,
    update_inventory_item,
    validate_inventory_payload,
)
from models.settings_model import get_settings_dict

inventory_bp = Blueprint("inventory", __name__, url_prefix="/inventory")


@inventory_bp.route("/", methods=["GET", "POST"])
def index():
    db = get_db()
    settings = get_settings_dict(db)
    search = (request.args.get("q") or "").strip()
    category_filter = (request.args.get("category") or "").strip()
    status_filter = (request.args.get("status") or "").strip()

    form_data = {
        "item_name": "",
        "category": "Grains",
        "quantity": "",
        "unit": settings.get("default_unit", "kg"),
        "min_stock": "",
        "notes": "",
    }
    form_errors = {}
    open_modal = request.args.get("new") == "1"
    edit_item_id = None

    if request.method == "POST":
        action = request.form.get("action") or "create"
        form_data = {
            "item_name": request.form.get("item_name", ""),
            "category": request.form.get("category", ""),
            "quantity": request.form.get("quantity", ""),
            "unit": request.form.get("unit", ""),
            "min_stock": request.form.get("min_stock", ""),
            "notes": request.form.get("notes", ""),
        }
        cleaned, form_errors = validate_inventory_payload(form_data)

        if action == "update":
            id_raw = request.form.get("item_id", "")
            if not id_raw.isdigit():
                flash("Invalid inventory item ID.", "error")
                return redirect(url_for("inventory.index"))
            edit_item_id = int(id_raw)
            if not form_errors:
                if update_inventory_item(db, edit_item_id, cleaned):
                    flash(f"Updated {cleaned['item_name']}.", "success")
                    return redirect(url_for("inventory.index"))
                flash("Inventory item not found.", "error")
                return redirect(url_for("inventory.index"))
            open_modal = True
        else:
            if not form_errors:
                create_inventory_item(db, cleaned)
                flash(f"Added {cleaned['item_name']} to food inventory.", "success")
                return redirect(url_for("inventory.index"))
            open_modal = True

    all_items = list_inventory_items(db, search=search, category=category_filter, status=status_filter)
    per_page = int(settings.get("records_per_page", "12") or 12)
    page = max(1, request.args.get("page", 1, type=int))
    total_items = len(all_items)
    total_pages = max(1, (total_items + per_page - 1) // per_page)
    page = min(page, total_pages)
    items = all_items[(page - 1) * per_page : page * per_page]

    low_stock_count = sum(1 for i in list_inventory_items(db) if i["is_low_stock"])
    category_summaries = get_category_summaries(db)
    stock_logs = list_inventory_logs(db, limit=20)

    return render_template(
        "inventory.html",
        active_nav="inventory",
        items=items,
        total_items=total_items,
        page=page,
        total_pages=total_pages,
        low_stock_count=low_stock_count,
        categories=INVENTORY_CATEGORIES,
        units=VALID_UNITS,
        category_summaries=category_summaries,
        stock_logs=stock_logs,
        search=search,
        category_filter=category_filter,
        status_filter=status_filter,
        form_data=form_data,
        form_errors=form_errors,
        open_modal=open_modal,
        edit_item_id=edit_item_id,
    )


@inventory_bp.route("/<int:item_id>/adjust", methods=["POST"])
def adjust_stock_view(item_id: int):
    db = get_db()
    mode = (request.form.get("mode") or "").strip()
    note = (request.form.get("note") or "").strip()
    amount_raw = (request.form.get("amount") or "").strip()

    try:
        amount = round(float(amount_raw), 2)
    except ValueError:
        flash("Enter a valid numeric quantity for stock adjustment.", "error")
        return redirect(request.form.get("next") or url_for("inventory.index"))

    ok, msg = adjust_inventory_stock(db, item_id, mode=mode, amount=amount, note=note)
    flash(msg, "success" if ok else "error")
    return redirect(request.form.get("next") or url_for("inventory.index"))


@inventory_bp.route("/<int:item_id>/delete", methods=["POST"])
def delete_view(item_id: int):
    db = get_db()
    removed = delete_inventory_item(db, item_id)
    if removed:
        flash(f"Deleted {removed['item_name']} from inventory.", "success")
    else:
        flash("Inventory item not found.", "error")
    return redirect(url_for("inventory.index"))
