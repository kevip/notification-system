from pydantic import SecretStr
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

    secret_key: SecretStr = "token123"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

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


settings = Config()
