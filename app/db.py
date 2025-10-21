from typing import Any, AsyncGenerator

from sqlmodel import SQLModel, create_engine
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import create_engine as sqlalchemy_create_engine
from sqlalchemy.orm import sessionmaker, Session
from app.settings import get_settings

settings = get_settings()

# Create engine
primary_engine = create_async_engine(settings.ASYNC_DATABASE_URI, echo=True, future=True)
readonly_engine = create_async_engine(settings.ASYNC_DATABASE_URI_READ_ONLY, echo=True, future=True)

# since celery doesn't support async methods I'm using sync engine for background tasks
celery_primary_engine = sqlalchemy_create_engine(settings.SYNC_DATABASE_URI,)

# Create session factory

async_session = sessionmaker(
    primary_engine, class_=AsyncSession, expire_on_commit=False
)

async_readonly_session = sessionmaker(
    readonly_engine, class_=AsyncSession, expire_on_commit=False
)

celery_session = sessionmaker(bind = celery_primary_engine)
async def init_primary_db():
    async with primary_engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)


async def get_primary_session() -> AsyncGenerator[Any, Any]:
    async with async_session() as session:
        yield session

async def get_readonly_session() -> AsyncGenerator[Any, Any]:
    async with async_readonly_session() as session:
        yield session

def celery_primary_session() -> Session:
    return celery_session()