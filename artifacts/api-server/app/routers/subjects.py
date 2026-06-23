"""Subject routes."""
from fastapi import APIRouter, Depends, HTTPException
from app.auth import get_current_user_id
from app.database import execute, execute_one

router = APIRouter(prefix="/subjects", tags=["subjects"])


def _serialize(s: dict) -> dict:
    return {
        "id": s["id"],
        "name": s["name"],
        "description": s.get("description"),
        "icon": s.get("icon"),
        "color": s.get("color"),
    }


@router.get("")
async def list_subjects(clerk_id: str = Depends(get_current_user_id)):
    rows = execute("SELECT * FROM subjects ORDER BY name")
    return [_serialize(r) for r in rows]


@router.post("", status_code=201)
async def create_subject(
    body: dict,
    clerk_id: str = Depends(get_current_user_id),
):
    row = execute_one(
        """INSERT INTO subjects (name, description, icon, color)
           VALUES (%s, %s, %s, %s) RETURNING *""",
        (body["name"], body.get("description"), body.get("icon"), body.get("color")),
    )
    return _serialize(row)
