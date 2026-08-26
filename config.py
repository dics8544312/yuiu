"""
Конфигурация приложения
"""

import os
from pydantic_settings import BaseSettings
from typing import List, Optional


class Settings(BaseSettings):
    """Настройки приложения"""
    
    # Telegram Bot
    BOT_TOKEN: str
    ADMIN_IDS: str
    ERROR_LOG_CHANNEL_ID: Optional[int] = None
    
    # OpenAI
    OPENAI_API_KEY: str
    OPENAI_MODEL: str = "gpt-4o-mini"
    
    # Application
    DEBUG: bool = False
    
    # SQLite Database (встроенная)
    DATABASE_PATH: str = "bot_database.db"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
    
    @property
    def database_url(self) -> str:
        """URL для SQLite"""
        return f"sqlite+aiosqlite:///{self.DATABASE_PATH}"
    
    @property
    def admin_ids_list(self) -> List[int]:
        """Преобразует строку с ID админов в список"""
        return [int(admin_id.strip()) for admin_id in self.ADMIN_IDS.split(",") if admin_id.strip()]


settings = Settings()
