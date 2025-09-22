from motor.motor_asyncio import AsyncIOMotorClient
from .config import settings

class Database:
    client: AsyncIOMotorClient = None

db = Database()

async def get_database() -> AsyncIOMotorClient:
    return db.client

async def connect_to_mongo():
    """
    Connects to the MongoDB database.
    """
    db.client = AsyncIOMotorClient(settings.MONGO_URI)
    print("Connected to MongoDB.")

async def close_mongo_connection():
    """
    Closes the MongoDB connection.
    """
    db.client.close()
    print("Closed MongoDB connection.")
