from datetime import datetime, timedelta, timezone
from decimal import Decimal
from postgrest.exceptions import APIError
from app.core.db import db

IST = timezone(timedelta(hours=5, minutes=30))

def month_start() -> datetime:
    return datetime.now(IST).replace(day=1, hour=0, minute=0, second=0, microsecond=0)

def month_spend(project_id: str) -> Decimal:
    total, start = Decimal(0), 0
    while True:
        rows = (db.table("cost_records")
                .select("total_cost, usage_logs!inner(created_at, runs!inner(agents!inner(project_id)))")
                .eq("usage_logs.runs.agents.project_id", project_id)
                .gte("usage_logs.created_at", month_start().isoformat())
                .order("id").range(start, start + 999).execute().data)
        total += sum((Decimal(str(r["total_cost"])) for r in rows), Decimal(0))
        if len(rows) < 1000:
            return total
        start += 1000

def check_alerts(project_id: str) -> None:
    budgets = db.table("budgets").select("*").eq("project_id", project_id).execute().data
    if not budgets:
        return
    spend = month_spend(project_id)
    for budget in budgets:
        percent = spend / Decimal(str(budget["limit_amount"])) * 100
        for t in budget["thresholds"]:
            if percent >= t:
                try:
                    db.table("alerts").insert({"project_id": project_id, "threshold": t,
                        "period_start": month_start().date().isoformat(),
                        "message": f"Budget reached {t}%"}).execute()
                except APIError as e:
                    if e.code != "23505":
                        raise
