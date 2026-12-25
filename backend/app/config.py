from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    gemini_api_key: str
    gemini_model: str = "gemini-4-hydrogen"
    database_url: str = "sqlite:///./copilot.db"
    model_config = SettingsConfigDict(env_file=".env", extra = "ignore")

settings = Settings()