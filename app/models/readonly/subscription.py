from sqlalchemy.orm import relationship
from sqlmodel import Field, SQLModel, Relationship
from typing import Optional

class Subscription(SQLModel, table=True):
    __tablename__ = "subscriptions"
    __table_args__ = {"extend_existing": True}

    id: str = Field(primary_key=True)
    status: str | None = Field()
    user_id: str | None = Field(foreign_key="users.id", default=None)
    user: Optional["User"] = Relationship(back_populates="subscription",sa_relationship_kwargs={"lazy": "selectin"}, )