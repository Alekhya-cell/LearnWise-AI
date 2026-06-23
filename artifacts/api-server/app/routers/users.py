"""User profile routes."""
from fastapi import APIRouter, Depends, HTTPException
from app.auth import get_current_user_id
from app.database import execute, execute_one

router = APIRouter(prefix="/users", tags=["users"])


def _get_or_create_user(clerk_id: str) -> dict:
    """Get user by clerk_id, or create if not exists."""
    user = execute_one(
        "SELECT * FROM users WHERE clerk_id = %s", (clerk_id,)
    )
    if user:
        return user
    # Create default user record
    user = execute_one(
        """INSERT INTO users (clerk_id, email, role)
           VALUES (%s, %s, 'student') RETURNING *""",
        (clerk_id, f"{clerk_id}@placeholder.local"),
    )
    return user


def _serialize_user(u: dict) -> dict:
    return {
        "id": u["id"],
        "clerkId": u["clerk_id"],
        "email": u["email"],
        "firstName": u.get("first_name"),
        "lastName": u.get("last_name"),
        "role": u["role"],
        "grade": u.get("grade"),
        "school": u.get("school"),
        "avatarUrl": u.get("avatar_url"),
        "createdAt": str(u["created_at"]),
    }


@router.get("/me")
async def get_my_profile(clerk_id: str = Depends(get_current_user_id)):
    user = _get_or_create_user(clerk_id)
    return _serialize_user(user)


@router.put("/me")
async def update_my_profile(
    body: dict,
    clerk_id: str = Depends(get_current_user_id),
):
    user = _get_or_create_user(clerk_id)
    updates = {}
    allowed = ["first_name", "last_name", "role", "grade", "school", "email"]
    if "firstName" in body:
        updates["first_name"] = body["firstName"]
    if "lastName" in body:
        updates["last_name"] = body["lastName"]
    if "role" in body:
        updates["role"] = body["role"]
    if "grade" in body:
        updates["grade"] = body["grade"]
    if "school" in body:
        updates["school"] = body["school"]
    if "email" in body:
        updates["email"] = body["email"]

    if not updates:
        return _serialize_user(user)

    set_clause = ", ".join(f"{k} = %s" for k in updates)
    values = list(updates.values()) + [user["id"]]
    updated = execute_one(
        f"UPDATE users SET {set_clause}, updated_at = NOW() WHERE id = %s RETURNING *",
        values,
    )
    return _serialize_user(updated)
