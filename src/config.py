import os
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


def get_env_file() -> str:
    environment = os.getenv("ENVIRONMENT", "local")
    return f"env/env.{environment}.ini"


class Settings(BaseSettings):
    LOG_LEVEL: str = "INFO"

    # Model directory
    MODEL_DIR: Path = Path("models")

    # Price prediction (regression) models. Two variants are loaded so that
    # /predict/price can route to a specific one via the `variant` query param.
    PRICE_STANDARD_MODEL_PATH: Path = MODEL_DIR / "price_standard.joblib"
    PRICE_PREMIUM_MODEL_PATH: Path = MODEL_DIR / "price_premium.joblib"

    # Category classification (classifier) model.
    CATEGORY_MODEL_PATH: Path = MODEL_DIR / "category_classifier.joblib"

    model_config = SettingsConfigDict(
        env_file=get_env_file(),
        env_file_encoding="utf-8",
        env_prefix="",
        case_sensitive=True,
    )


settings = Settings()
