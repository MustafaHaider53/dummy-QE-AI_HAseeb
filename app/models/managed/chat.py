from app.helpers import now
from datetime import datetime
from sqlmodel import SQLModel, Field
from sqlalchemy import Index


class Message(SQLModel, table=True):
    __tablename__ = "messages"
    __table_args__ = (
        Index("ix_messages_user_id", "user", "id"),)
    id: int = Field( primary_key=True)
    user: str
    message: str
    is_bot: bool
    created_at: datetime = Field(default_factory=now, nullable=False)

    def __str__(self):
        return f"ID: {self.id} - USER: {self.user} - MESSAGE: {self.message} - IS_BOT: {self.is_bot} - CREATE_AT: {self.created_at}"