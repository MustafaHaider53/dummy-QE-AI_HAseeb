from sqlmodel import Field, SQLModel


class Group(SQLModel, table=True):
    __tablename__ = "user_groups"
    __table_args__ = {"extend_existing": True}
    id: str = Field(primary_key=True)

    user_id: str = Field(foreign_key="users.id")
    tenant_id: str = Field(foreign_key="tenants.id")
    group: str = Field()
    is_active: bool = Field()
