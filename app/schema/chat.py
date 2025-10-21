from asyncpg import DuplicateSchemaError
from pydantic import BaseModel
from datetime import datetime

# Pydantic models

class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    response: str
    session_id: str
    timestamp: str


class SessionInfo(BaseModel):
    session_id: str
    created_at: str
    message_count: int

class MessageSchema(BaseModel):
    id: int
    message: str
    user: str
    is_bot: bool
    created_at: datetime

    class Config:
        from_attribute= True

class MessageListSchema(BaseModel):
    items: list[MessageSchema]
    page: int
    pages: int
    size: int
    total: int
    