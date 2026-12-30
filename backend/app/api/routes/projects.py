from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from app.core.auth import current_user_id
from app.core.db import db

router = APIRouter(prefix="/projects", tags=["projects"])

class ProjectIn(BaseModel):
    name: str

@router.post("")
def create_project(body: ProjectIn, uid: str = Depends(current_user_id)):
    return db.table("projects").insert({"name": body.name, "user_id": uid}).execute().data[0]

@router.get("")
def list_projects(uid: str = Depends(current_user_id)):
    return db.table("projects").select("*").eq("user_id", uid).execute().data

@router.get("/{project_id}")
def get_project(project_id: UUID, uid: str = Depends(current_user_id)):
    res = db.table("projects").select("*").eq("id", str(project_id)).eq("user_id", uid).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Not found")
    return res.data[0]
