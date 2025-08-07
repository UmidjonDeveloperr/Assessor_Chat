from dataclasses import dataclass
from datetime import datetime
from typing import Optional
import asyncpg

@dataclass
class Conversation:
    id: int
    is_group: bool
    name: Optional[str]
    created_at: datetime

    @classmethod
    def from_record(cls, record: asyncpg.Record) -> "Conversation":
        return cls(**dict(record))
