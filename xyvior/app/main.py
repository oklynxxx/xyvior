from fastapi import FastAPI, Request, Response
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import uuid

from app.core.database import connect_to_mongo, close_mongo_connection, db
from app.routers import lessons, deep_dives, conversations, interactions
from app.services.db_service import user_service, lesson_service, initialize_services

@asynccontextmanager
async def lifespan(app: FastAPI):
    # on startup
    await connect_to_mongo()
    initialize_services(db.client)
    yield
    # on shutdown
    await close_mongo_connection()

app = FastAPI(title="Xyvior", version="0.1.0", lifespan=lifespan)

# Include routers
app.include_router(lessons.router, prefix="/api", tags=["lessons"])
app.include_router(deep_dives.router, tags=["deep_dives"])
app.include_router(conversations.router, prefix="/api", tags=["conversations"])
app.include_router(interactions.router, prefix="/api", tags=["interactions"])


# Mount static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Setup Jinja2 templates
templates = Jinja2Templates(directory="app/templates")

from app.services.llm_service import llm_service
import asyncio

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request, response: Response):
    """
    This is the main endpoint. It handles user identification and serves the main page.
    """
    user_id = request.cookies.get("user_id")
    if not user_id:
        # Create a new user if one doesn't exist
        new_username = str(uuid.uuid4())
        user = await user_service.create_user(username=new_username)
        user_id = str(user.id)
        response.set_cookie(key="user_id", value=user_id, httponly=True)

    initial_topics = [
        "The Psychology of Habits",
        "Introduction to Black Holes",
        "The Basics of Machine Learning",
        "The Art of Negotiation"
    ]

    tasks = [llm_service.generate_lesson(topic) for topic in initial_topics]
    lessons_data = await asyncio.gather(*tasks)

    # Save generated lessons to the database
    for lesson in lessons_data:
        await lesson_service.save_lesson(lesson)

    return templates.TemplateResponse("index.html", {
        "request": request,
        "title": "Xyvior",
        "lessons": lessons_data,
        "user_id": user_id
    })
