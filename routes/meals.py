from flask import Blueprint, render_template, request
from models.meal_data import AGE_GROUPS, MEAL_TYPES, MEAL_IDEAS, filter_meals

meals_bp = Blueprint("meals", __name__, url_prefix="/meals")


@meals_bp.route("/")
def index():
    search = (request.args.get("q") or "").strip()
    age_group = (request.args.get("age_group") or "").strip()
    meal_type = (request.args.get("meal_type") or "").strip()

    meals = filter_meals(search=search, age_group=age_group, meal_type=meal_type)
    return render_template(
        "meals.html",
        active_nav="meals",
        meals=meals,
        total_meals=len(MEAL_IDEAS),
        age_groups=AGE_GROUPS,
        meal_types=MEAL_TYPES,
        selected_age_group=age_group,
        selected_meal_type=meal_type,
        search=search,
    )
