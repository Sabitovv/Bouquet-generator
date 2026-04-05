from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    openai_api_key: str = ""
    openai_parse_model: str = "gpt-4.1-mini"
    openai_explain_model: str = "gpt-4.1-mini"
    openai_image_model: str = "gpt-image-1"
    data_file: str = "./data/mock_inventory.json"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()
