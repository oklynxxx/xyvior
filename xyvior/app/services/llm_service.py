import openai
from app.core.config import settings
from app.models.lesson import Lesson

class LLMService:
    def __init__(self):
        self.client = openai.AsyncOpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=settings.OPENROUTER_API_KEY,
        )

    async def generate_lesson(self, topic: str) -> Lesson:
        """
        Generates a micro-lesson on a given topic.
        """
        prompt = f"""
        Create a bite-sized micro-lesson about "{topic}".
        The lesson should be engaging, concise, and easy to understand for a general audience.
        Format the output as a JSON object with the following keys: "topic", "content", "tags", "difficulty".
        - "topic": The main topic of the lesson.
        - "content": The main text of the lesson. Keep it under 150 words.
        - "tags": A list of relevant keywords or tags.
        - "difficulty": "easy", "medium", or "hard".

        Example:
        {{
            "topic": "The Roman Empire",
            "content": "The Roman Empire was one of the most powerful empires in history...",
            "tags": ["history", "rome", "ancient civilization"],
            "difficulty": "easy"
        }}
        """

        try:
            response = await self.client.chat.completions.create(
                model=settings.OPENROUTER_MODEL,
                messages=[
                    {"role": "system", "content": "You are an expert educator creating engaging micro-lessons."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.7,
            )
            lesson_data = response.choices[0].message.content
            # Basic parsing, can be improved with a more robust JSON parser
            import json
            lesson_dict = json.loads(lesson_data)
            return Lesson(**lesson_dict)
        except Exception as e:
            print(f"Error generating lesson: {e}")
            # Fallback lesson
            return Lesson(
                topic=topic,
                content="Could not generate a lesson at this moment. Please try again later.",
                tags=[],
                difficulty="easy"
            )

llm_service = LLMService()

    async def suggest_new_topics(self, liked_topics: list[str]) -> list[str]:
        """
        Suggests new topics based on a list of liked topics.
        """
        if not liked_topics:
            return []

        prompt = f"""
        Based on the user's interest in the following topics: {", ".join(liked_topics)},
        suggest 5 new, related topics that they might enjoy learning about.
        Return the topics as a JSON list of strings.

        Example:
        ["The Silk Road", "The Mongol Empire", "The History of Tea"]
        """
        try:
            response = await self.client.chat.completions.create(
                model=settings.OPENROUTER_MODEL,
                messages=[
                    {"role": "system", "content": "You are a topic suggestion engine for a learning app."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.8,
            )
            topics_data = response.choices[0].message.content
            import json
            return json.loads(topics_data)
        except Exception as e:
            print(f"Error suggesting new topics: {e}")
            return []
