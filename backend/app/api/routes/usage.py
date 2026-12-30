from typing import Literal
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from postgrest.exceptions import APIError
from pydantic import BaseModel, Field
from app.core.auth import current_user_id
from app.core.db import db
from app.services.alerts import check_alerts
from app.services.cost import get_price, save_cost

router = APIRouter(prefix="/usage", tags=["usage"])

class UsageIn(BaseModel):
    agent_id: UUID
    request_id: str = Field(min_length=1)
    model: str
    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)
    cache_read_tokens: int = Field(default=0, ge=0)
    cache_write_tokens: int = Field(default=0, ge=0)
    status: Literal["completed", "failed"]
    duration_ms: int = Field(ge=0)

@router.post("/ingest")
def ingest(body: UsageIn, uid: str = Depends(current_user_id)):
    owned = (db.table("agents").select("id, project_id, projects!inner(user_id)")
             .eq("id", str(body.agent_id)).eq("projects.user_id", uid).execute())
    if not owned.data:
        raise HTTPException(status_code=404, detail="Agent not found")
    try:
        price = get_price(body.model)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    run = db.table("runs").insert({"agent_id": str(body.agent_id), "status": body.status,
                                   "duration_ms": body.duration_ms}).execute().data[0]
    row = body.model_dump(exclude={"agent_id", "status", "duration_ms"})
    row.update(run_id=run["id"], source_type="simulated")
    try:
        saved = db.table("usage_logs").insert(row).execute().data[0]
    except APIError as e:
        db.table("runs").delete().eq("id", run["id"]).execute()
        if e.code == "23505":
            raise HTTPException(status_code=409, detail="Duplicate request_id")
        raise
    save_cost(saved, price)
    check_alerts(owned.data[0]["project_id"])
    return saved


