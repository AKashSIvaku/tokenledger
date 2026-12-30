import calendar
from datetime import datetime
from decimal import Decimal
from app.services.alerts import IST, month_spend

def forecast(project_id: str) -> dict:
    today = datetime.now(IST)
    days = calendar.monthrange(today.year, today.month)[1]
    spent = month_spend(project_id)
    projected = spent / Decimal(today.day) * days
    return {"spent": float(spent), "projected": round(float(projected), 5),
            "elapsed_days": today.day, "days_in_month": days,
            "note": "Assumes the same average daily spend; today counts as a full day"}
