from datetime import date, datetime


def now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def log_activity(db, entity_type: str, action: str, summary: str):
    db.execute(
        "INSERT INTO activity_logs (entity_type, action, summary, created_at) VALUES (?, ?, ?, ?)",
        (entity_type, action, summary, now_str()),
    )


def get_recent_activities(db, limit: int = 12):
    rows = db.execute(
        "SELECT id, entity_type, action, summary, created_at FROM activity_logs ORDER BY id DESC LIMIT ?",
        (limit,),
    ).fetchall()
    return [dict(r) for r in rows]


def format_display_date(iso_date_str: str, fmt: str = "DD MMM YYYY") -> str:
    if not iso_date_str:
        return ""
    try:
        d = date.fromisoformat(iso_date_str[:10])
    except ValueError:
        return iso_date_str
    if fmt == "YYYY-MM-DD":
        return d.strftime("%Y-%m-%d")
    if fmt == "DD/MM/YYYY":
        return d.strftime("%d/%m/%Y")
    return d.strftime("%d %b %Y")
