from dataclasses import dataclass
from datetime import datetime
from typing import Optional
import asyncpg

@dataclass
class FileMetadata:
    attachment_id: int
    conversation_id: int
    sender_id: int
    file_name: Optional[str]
    file_type: str
    description: Optional[str]
    file_size: Optional[int]
    created_at: Optional[datetime] = None
    id: Optional[int] = None

    @classmethod
    def from_record(cls, record: asyncpg.Record) -> "FileMetadata":
        return cls(**dict(record))
