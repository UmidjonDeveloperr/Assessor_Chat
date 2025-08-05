from datetime import datetime
from pydantic import BaseModel


class ConversationCreateResponse(BaseModel):
    id: int
    name: str
    is_group: bool
    created_at: datetime

    class Config:
        from_attributes = True

class ConversationRead(BaseModel):
    id: int
    is_group: bool
    name: str | None
    created_at: datetime

    class Config:
        from_attributes = True