from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    MONGO_URI: str
    OPENROUTER_API_KEY: str
    OPENROUTER_MODEL: str = "x-ai/grok-4-fast:free"

    model_config = SettingsConfigDict(env_file=".env")

settings = Settings()
