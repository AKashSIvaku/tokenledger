from decimal import Decimal
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from app.api.routes.agents import my_project_ids
from app.core.auth import current_user_id
from app.core.db import db
from app.services.forecast import forecast
from app.services.alerts import check_alerts, month_spend

router = APIRouter(tags=["budgets and alerts"])

class BudgetIn(BaseModel):
    project_id: UUID
    limit_amount: Decimal = Field(gt=0)

@router.post("/budgets")
def set_budget(body: BudgetIn, uid: str = Depends(current_user_id)):
    pid = str(body.project_id)
    if pid not in my_project_ids(uid):
        raise HTTPException(status_code=404, detail="Project not found")
    db.table("budgets").delete().eq("project_id", pid).execute()
    db.table("budgets").insert({"project_id": pid, "limit_amount": str(body.limit_amount)}).execute()
    check_alerts(pid)
    return {"limit": float(body.limit_amount), "spent_this_month": float(month_spend(pid))}

@router.get("/alerts")
def list_alerts(uid: str = Depends(current_user_id)):
    ids = my_project_ids(uid)
    return db.table("alerts").select("*").in_("project_id", ids).execute().data if ids else []

@router.patch("/alerts/{alert_id}/read")
def mark_read(alert_id: UUID, uid: str = Depends(current_user_id)):
    res = (db.table("alerts").update({"status": "read"}).eq("id", str(alert_id))
           .in_("project_id", my_project_ids(uid)).execute())
    if not res.data:
        raise HTTPException(status_code=404, detail="Alert not found")
    return res.data[0]

@router.get("/forecast/{project_id}")
def get_forecast(project_id: UUID, uid: str = Depends(current_user_id)):
    if str(project_id) not in my_project_ids(uid):
        raise HTTPException(status_code=404, detail="Project not found")
    return forecast(str(project_id))

