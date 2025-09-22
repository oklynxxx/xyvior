from fastapi import APIRouter, Depends, Body, Cookie
from app.services.llm_service import llm_service, LLMService
from app.services.db_service import conversation_service
from app.models.lesson import Conversation, ConversationMessage
from app.core.config import settings
from typing import List
from uuid import UUID

router = APIRouter()

@router.post("/conversations/ask", response_model=ConversationMessage)
async def ask_question(
    lesson_id: UUID = Body(...),
    lesson_topic: str = Body(...),
    lesson_content: str = Body(...),
    history: List[ConversationMessage] = Body([]),
    question: str = Body(...),
    user_id: str | None = Cookie(None),
    llm: LLMService = Depends(lambda: llm_service)
):
    """
    Asks a question, gets a response, and saves the conversation.
    """
    if not user_id:
        # In a real app, you'd handle this more gracefully
        return ConversationMessage(role="assistant", content="Could not identify user. Please refresh and try again.")

    user_message = ConversationMessage(role="user", content=question)

    # Construct the prompt
    prompt_history = history + [user_message]
    prompt = f"""
    You are a friendly and knowledgeable tutor. A user is currently learning about "{lesson_topic}".
    The lesson content is: "{lesson_content}"
    Here is the conversation history:
    """
    for msg in prompt_history:
        prompt += f"{msg.role.title()}: {msg.content}\n"
    prompt += "Assistant:"

    try:
        response = await llm.client.chat.completions.create(
            model=settings.OPENROUTER_MODEL,
            messages=[
                {"role": "system", "content": "You are a helpful tutor integrated into a learning app."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.5,
            stop=["User:"]
        )
        answer = response.choices[0].message.content.strip()
        assistant_message = ConversationMessage(role="assistant", content=answer)

        # Save the conversation
        conversation = Conversation(
            lesson_id=lesson_id,
            user_id=UUID(user_id),
            messages=prompt_history + [assistant_message]
        )
        await conversation_service.save_conversation(conversation)

        return assistant_message
    except Exception as e:
        print(f"Error generating answer: {e}")
        return ConversationMessage(role="assistant", content="I'm sorry, I couldn't process that question.")
