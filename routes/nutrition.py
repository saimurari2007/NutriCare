from flask import Blueprint, render_template, request
from models.nutrition_data import NUTRITION_TOPICS, get_nutrition_topics

nutrition_bp = Blueprint("nutrition", __name__, url_prefix="/nutrition")


@nutrition_bp.route("/")
def index():
    search = (request.args.get("q") or "").strip()
    category = (request.args.get("category") or "All").strip()
    selected_slug = (request.args.get("topic") or "").strip()

    topics = get_nutrition_topics(search=search, category=category)
    categories = ["All", "Micronutrients", "Macronutrients & Balance", "Feeding & Hygiene"]

    selected_topic = None
    if selected_slug:
        selected_topic = next((t for t in NUTRITION_TOPICS if t["slug"] == selected_slug), None)

    return render_template(
        "nutrition.html",
        active_nav="nutrition",
        topics=topics,
        all_topics_count=len(NUTRITION_TOPICS),
        categories=categories,
        selected_category=category,
        search=search,
        selected_topic=selected_topic,
    )
