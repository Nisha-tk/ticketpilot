from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    database_url: str
    llm_api_key: str
    llm_base_url: str
    llm_model: str
    redis_url : str
    jwt_secret: str
    frontend_origin: str

    model_config = {
        "env_file": ".env"
    }

settings = Settings()