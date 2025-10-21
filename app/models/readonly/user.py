from sqlmodel import Field, SQLModel, Relationship
from typing import Optional
class User(SQLModel, table=True):
    __tablename__ = "users"
    __table_args__ = {"extend_existing": True}

    # Define columns explicitly - no autoloading to avoid async issues
    id: str = Field(primary_key=True)
    email: str = Field()
    active: bool = Field()
    # tenant: Optional[str] = relationship("Tenant", back_populates="user", viewonly=True)
    subscription: Optional["Subscription"] = Relationship(back_populates= "user" ,sa_relationship_kwargs={
            "uselist": False,
            "lazy": "selectin",   # or "joined"
            "cascade": "all, delete-orphan",
        },)