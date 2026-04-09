from pydantic_settings import BaseSettings
from pydantic import ConfigDict
from typing import Literal


class Settings(BaseSettings):
    model_config = ConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra="ignore",                    # ignora campos do .env que não estão aqui
        protected_namespaces=("settings_",),  # resolve warning de model_*
    )

    # Binance
    binance_api_key: str = ""
    binance_secret_key: str = ""
    binance_testnet: bool = True

    # OpenRouter
    openrouter_api_key: str = ""
    openrouter_base_url: str = "https://openrouter.ai/api/v1"

    # Modelos (sem conflito com namespace model_)
    model_fast: str = ""
    model_analysis: str = ""

    # Telegram (opcional por enquanto)
    telegram_bot_token: str = ""
    telegram_chat_id: str = ""

    # Database
    database_url: str = "postgresql+asyncpg://trading:trading123@db:5432/trading"
    redis_url: str = "redis://redis:6379"

    # Trading
    trading_pair: str = "BTCUSDT"
    trading_mode: Literal["paper", "testnet", "live"] = "paper"
    loop_interval: int = 60
    max_risk_per_trade: float = 0.01


settings = Settings()
