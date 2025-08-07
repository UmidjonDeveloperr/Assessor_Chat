from dataclasses import dataclass
from datetime import datetime
from typing import Optional
import asyncpg

@dataclass
class Message:
    id: int
    conversation_id: int
    sender_id: int
    content: Optional[str]
    created_at: datetime

    @classmethod
    def from_record(cls, record: asyncpg.Record) -> "Message":
        return cls(**dict(record))
