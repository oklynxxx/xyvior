# Xyvior

Xyvior is a learning application that replaces endless scrolling with personalized, bite-sized educational content. It aims to be as engaging and addictive as platforms like TikTok, but for learning.

## Features

- **Adaptive Micro-Lessons Feed**: A stream of LLM-generated or curated content tailored to your interests.
- **Contextual Deep Dives**: Instantly generate more in-depth articles or mini-courses on any topic.
- **Personalized Learning Profile**: The app learns what you know and what you're curious about, offering spaced repetition, challenges, and project ideas.
- **Mood-Based Learning**: Get quick facts, puzzles, or light content when you're short on time.
- **Conversational Feed**: Ask questions on any topic and get instant answers from the LLM.

## Tech Stack

- **Backend**: FastAPI
- **Frontend**: Jinja2, HTML, CSS, JavaScript
- **Database**: MongoDB
- **LLM**: OpenRouter (`x-ai/grok-4-fast:free`)

## Setup

1.  Clone the repository.
2.  Create a `.env` file in the `xyvior` directory and add your `MONGO_URI` and `OPENROUTER_API_KEY`.
3.  Install the dependencies: `pip install -r requirements.txt`
4.  Run the application: `uvicorn app.main:app --reload`
