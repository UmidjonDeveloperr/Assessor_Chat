from datetime import datetime
from pydantic import BaseModel


class AllMessagesResponse(BaseModel):
    type: str
    id: int
    conversation_id: int
    attachment_id: int | None
    sender_id: int | None
    content: str | None
    file_name: str | None
    file_type: str | None
    description: str | None
    file_size: int | None
    is_read: bool
    created_at: datetime
