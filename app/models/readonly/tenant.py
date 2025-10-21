from sqlmodel import Field, SQLModel


class Tenant(SQLModel, table=True):
    __tablename__ = "tenants"
    __table_args__ = {"extend_existing": True}

    id: str = Field(primary_key=True)
    user_id: str | None = Field(foreign_key="users.id")
    trial_used: bool = Field()
