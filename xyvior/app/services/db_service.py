from motor.motor_asyncio import AsyncIOMotorClient
from app.core.database import db
from app.models.user import User
from app.models.lesson import Lesson, LessonInteraction, Conversation
from uuid import UUID

class UserService:
    def __init__(self, database: AsyncIOMotorClient):
        self.collection = database.get_database("xyvior").get_collection("users")

    async def create_user(self, username: str) -> User:
        user = User(username=username)
        await self.collection.insert_one(user.model_dump())
        return user

    async def get_user_by_username(self, username: str) -> User | None:
        user_data = await self.collection.find_one({"username": username})
        return User(**user_data) if user_data else None

class LessonService:
    def __init__(self, database: AsyncIOMotorClient):
        self.collection = database.get_database("xyvior").get_collection("lessons")

    async def save_lesson(self, lesson: Lesson) -> Lesson:
        await self.collection.insert_one(lesson.model_dump())
        return lesson

    async def get_lesson_by_id(self, lesson_id: UUID) -> Lesson | None:
        lesson_data = await self.collection.find_one({"id": lesson_id})
        return Lesson(**lesson_data) if lesson_data else None

class InteractionService:
    def __init__(self, database: AsyncIOMotorClient):
        self.collection = database.get_database("xyvior").get_collection("interactions")

    async def log_interaction(self, interaction: LessonInteraction):
        await self.collection.insert_one(interaction.model_dump())

class ConversationService:
    def __init__(self, database: AsyncIOMotorClient):
        self.collection = database.get_database("xyvior").get_collection("conversations")

    async def save_conversation(self, conversation: Conversation) -> Conversation:
        # Using upsert to either create a new conversation or update an existing one
        await self.collection.update_one(
            {"id": conversation.id},
            {"$set": conversation.model_dump()},
            upsert=True
        )
        return conversation

# Instantiate services, will be initialized in main.py after connecting to mongo
user_service: UserService
lesson_service: LessonService
interaction_service: InteractionService
conversation_service: ConversationService

def initialize_services(database: AsyncIOMotorClient):
    global user_service, lesson_service, interaction_service, conversation_service
    user_service = UserService(database)
    lesson_service = LessonService(database)
    interaction_service = InteractionService(database)
    conversation_service = ConversationService(database)
