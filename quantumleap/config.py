# Project settings

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Quantumleap"
    api_version: str = "v1"
    output_dir: str = "output"
    summary_path: str = "output/final_status.json"
    event_log_path: str = "output/final_events.jsonl"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="QUANTUMLEAP_",
        extra="ignore",
    )


settings = Settings()