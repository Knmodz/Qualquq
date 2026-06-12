import os
from dotenv import load_dotenv
from pydantic import BaseSettings

load_dotenv()


class Settings(BaseSettings):
    """Application settings"""
    
    # Telegram
    bot_token: str = os.getenv("BOT_TOKEN", "")
    bot_username: str = os.getenv("BOT_USERNAME", "@ursostore7_bot")
    
    # Database
    database_url: str = os.getenv(
        "DATABASE_URL",
        "postgresql://user:password@localhost:5432/ursostore_db"
    )
    
    # APIs
    payment_api_key: str = os.getenv("PAYMENT_API_KEY", "")
    payment_api_secret: str = os.getenv("PAYMENT_API_SECRET", "")
    financial_inst_api_key: str = os.getenv("FINANCIAL_INST_API_KEY", "")
    financial_inst_api_url: str = os.getenv("FINANCIAL_INST_API_URL", "")
    
    # Admin
    admin_ids: list = [int(x.strip()) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip()]
    support_username: str = os.getenv("SUPPORT_USERNAME", "@KUSHHSUPORTE")
    
    # Security
    secret_key: str = os.getenv("SECRET_KEY", "your_secret_key")
    jwt_secret: str = os.getenv("JWT_SECRET", "your_jwt_secret")
    
    # Environment
    environment: str = os.getenv("ENVIRONMENT", "development")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()