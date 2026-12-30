from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from app.core.auth import current_user_id
from app.core.db import db

router = APIRouter(prefix="/agents", tags=["agents"])

class AgentIn(BaseModel):
    project_id: UUID
    name: str

def my_project_ids(uid: str) -> list[str]:
    rows = db.table("projects").select("id").eq("user_id", uid).execute().data
    return [row["id"] for row in rows]

@router.post("")
def create_agent(body: AgentIn, uid: str = Depends(current_user_id)):
    if str(body.project_id) not in my_project_ids(uid):
        raise HTTPException(status_code=404, detail="Project not found")
    row = {"project_id": str(body.project_id), "name": body.name}
    return db.table("agents").insert(row).execute().data[0]

@router.get("")
def list_agents(uid: str = Depends(current_user_id)):
    ids = my_project_ids(uid)
    if not ids:
        return []
    return db.table("agents").select("*").in_("project_id", ids).execute().data
