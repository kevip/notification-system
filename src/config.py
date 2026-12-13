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

    mail_username: str
    mail_password: str
    mail_port: str
    mail_server: str
    mail_tls: str
    mail_ssl: str
    TWILIO_API_KEY: str
    TWILIO_API_SECRET: str
    TWILIO_ACCOUNT_SID: str
    TWILIO_FROM_NUMBER: str

    secret_key: SecretStr = "token123"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30


settings = Config()
