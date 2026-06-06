import os
from dotenv import load_dotenv
load_dotenv()

class DatabaseSettings:

    USER=os.getenv('DB_USER')
    PORT=os.getenv('DB_PORT', 5432)
    PASSWORD=os.getenv('DB_PASSWORD')
    NAME=os.getenv('DB_NAME')
    HOST=os.getenv('DB_HOST', 'localhost')

    # async для приложения
    url_async=f'postgresql+asyncpg://{USER}:{PASSWORD}@{HOST}:{PORT}/{NAME}'
    # sync для Alembic
    url_sync=f'postgresql://{USER}:{PASSWORD}@{HOST}:{PORT}/{NAME}'

class AccessToken:
    SECRET_KEY: str = 'secrets.token_urlsafe(32)'
    ALGORITHM: str = "HS256"
    TOKEN_EXPIRE_MINUTES: int = 12330

class RefreshToken:
    SECRET_KEY: str = 'secrets.token_urlsafe(32)'
    ALGORITHM: str = "HS256"
    TOKEN_EXPIRE_DAYS: int = 7

    TOKEN_COOKIE_NAME: str = "refresh_token"
    COOKIE_HTTPONLY: bool = True
    COOKIE_SAMESITE: str = None
    COOKIE_SECURE: bool = False

class Settings:
    db = DatabaseSettings()
    api_version_prefix = '/v1'
    access = AccessToken()
    refresh = RefreshToken()
    
settings = Settings()