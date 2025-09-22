from fastapi import APIRouter, Depends, Cookie
from app.services.llm_service import llm_service, LLMService
from app.services.db_service import lesson_service, interaction_service
from app.models.lesson import Lesson
import random
from uuid import UUID

router = APIRouter()

TOPIC_BANK = [
    "The Fermi Paradox", "The Great Wall of China", "The History of Jazz", "The Science of Sleep",
    "Cryptography and Modern Security", "The Philosophy of Stoicism", "The Future of Artificial Intelligence",
    "The Basics of Neuroscience", "The Impact of Social Media", "Understanding Climate Change",
    "The World of Fungi", "The Art of Cinematography", "The Evolution of Video Games"
]

@router.post("/lessons/", response_model=Lesson)
async def create_lesson(
    topic: str,
    llm: LLMService = Depends(lambda: llm_service)
):
    """
    Creates a new lesson, saves it to the database, and returns it.
    """
    lesson = await llm.generate_lesson(topic)
    await lesson_service.save_lesson(lesson)
    return lesson

@router.get("/lessons/random", response_model=Lesson)
async def get_random_lesson(
    user_id: str | None = Cookie(None),
    llm: LLMService = Depends(lambda: llm_service)
):
    """
    Generates a random or personalized lesson, saves it, and returns it.
    """
    topic = random.choice(TOPIC_BANK) # Default
    if user_id:
        # Get liked lessons
        interactions = await interaction_service.collection.find(
            {"user_id": UUID(user_id), "interaction_type": "like"}
        ).to_list(length=10)

        if interactions:
            liked_lesson_ids = [i['lesson_id'] for i in interactions]
            liked_lessons = await lesson_service.collection.find(
                {"id": {"$in": liked_lesson_ids}}
            ).to_list(length=10)
            liked_topics = [l['topic'] for l in liked_lessons]

            suggested_topics = await llm.suggest_new_topics(liked_topics)
            if suggested_topics:
                topic = random.choice(suggested_topics)

    lesson = await llm.generate_lesson(topic)
    await lesson_service.save_lesson(lesson)
    return lesson
