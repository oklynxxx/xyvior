from fastapi import APIRouter, Request, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from app.services.llm_service import llm_service, LLMService
from app.core.config import settings

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

@router.get("/deep-dive/{topic}", response_class=HTMLResponse)
async def get_deep_dive(
    request: Request,
    topic: str,
    llm: LLMService = Depends(lambda: llm_service)
):
    """
    Generates a deep dive article on a given topic.
    """
    prompt = f"""
    Write a detailed and engaging article about "{topic}".
    The article should be well-structured, informative, and accessible to a curious learner.
    Use Markdown for formatting (e.g., headings, bold text, lists).
    Start with an introduction, then provide a few key sections, and end with a conclusion.
    The article should be at least 500 words long.
    """

    try:
        response = await llm.client.chat.completions.create(
            model=settings.OPENROUTER_MODEL,
            messages=[
                {"role": "system", "content": "You are an expert writer, creating in-depth educational articles."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.7,
        )
        article_content = response.choices[0].message.content
        # A simple markdown to html conversion
        import markdown
        html_content = markdown.markdown(article_content)

    except Exception as e:
        print(f"Error generating deep dive: {e}")
        html_content = "<p>Could not generate a deep dive at this moment. Please try again later.</p>"

    return templates.TemplateResponse("deep_dive.html", {
        "request": request,
        "topic": topic,
        "content": html_content
    })
