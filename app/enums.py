from enum import Enum

class BaseEnum(Enum):
    @classmethod
    def values(cls) -> list :
        return [item.value for item in cls]

class TokenScope(BaseEnum):
    TENANT = "TENANT"
    USER = "USER"

class Event(BaseEnum):
    CHAT = "CHAT"