from dataclasses import dataclass
from datetime import datetime
import asyncpg

@dataclass
class ConversationParticipant:
    id: int
    conversation_id: int
    user_id: int
    created_at: datetime

    @classmethod
    def from_record(cls, record: asyncpg.Record) -> "ConversationParticipant":
        return cls(**dict(record))
