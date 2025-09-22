from fastapi import APIRouter, Depends, Body, Cookie
from app.services.db_service import interaction_service
from app.models.lesson import LessonInteraction
from uuid import UUID

router = APIRouter()

@router.post("/interactions/log", status_code=204)
async def log_user_interaction(
    lesson_id: UUID = Body(...),
    interaction_type: str = Body(...), # "like", "deep_dive", etc.
    user_id: str | None = Cookie(None)
):
    """
    Logs a user interaction with a lesson.
    """
    if not user_id:
        return

    interaction = LessonInteraction(
        lesson_id=lesson_id,
        user_id=UUID(user_id),
        interaction_type=interaction_type
    )
    await interaction_service.log_interaction(interaction)
    return
