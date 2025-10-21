import json

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    API_VERSION: int = 1
    POSTGRES_USER: str = '***'
    POSTGRES_PASSWORD: str = '***'
    POSTGRES_DB: str = '***'
    OPENAI_API_KEY: str = '***'
    ALGORITHM: str = '***'
    SECRET_KEY: str = '***'
    DEBUG: bool = 'False'
    ASYNC_DATABASE_URI: str = '***'
    ASYNC_DATABASE_URI_READ_ONLY: str = '***'
    SYNC_DATABASE_URI:str = '***'
    CELERY_BROKER_URL: str = '***'
    CELERY_RESULT_BACKEND: str = '***'
    FIREBASE_DATABASE_URL: str = '***'
    model_config = SettingsConfigDict(env_file="app/envs/.env")


def firebase_config():
    with open('app/envs/key.json', 'r') as file:
        credentials= json.load(file)
    return credentials

