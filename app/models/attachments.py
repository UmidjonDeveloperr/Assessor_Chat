from dataclasses import dataclass
from datetime import datetime
from typing import Optional
import asyncpg

@dataclass
class Attachment:
    conversation_id: int
    description: Optional[str]
    file: bytes
    file_type: str
    created_at: Optional[datetime] = None
    id: Optional[int] = None

    @classmethod
    def from_record(cls, record: asyncpg.Record) -> "Attachment":
        return cls(**dict(record))
