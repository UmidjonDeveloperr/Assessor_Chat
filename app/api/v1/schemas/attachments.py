from pydantic import BaseModel


class AttachmentCreate(BaseModel):
    message_id: int
    file: bytes
    file_type: str

class AttachmentReadResponse(BaseModel):
    message_id: int
    description: str
    file_type: str
