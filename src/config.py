from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Config(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf8")
    db_url: str
    db_port: str
    db_name: str
    db_user: str
    db_password: str
    db_host: str

    TWILIO_API_KEY: str
    TWILIO_API_SECRET: str
    TWILIO_ACCOUNT_SID: str
    TWILIO_FROM_NUMBER: str

    SECRET_KEY: SecretStr = Field(min_length=32)
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    MAIL_USERNAME:str
    MAIL_PASSWORD:str
    MAIL_FROM:str
    MAIL_PORT:str
    MAIL_SERVER:str
    MAIL_FROM_NAME:str
    MAIL_STARTTLS:bool = True
    MAIL_SSL_TLS:bool = False
    USE_CREDENTIALS:bool = True
    VALIDATE_CERTS:bool = True

    FIREBASE_CREDENTIALS_PATH: str
    FIREBASE_VAPID_KEY: str | None = None  # used by the web client, not the backend


settings = Config()
