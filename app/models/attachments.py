from sqlalchemy import Column, Integer, ForeignKey, String, func, DateTime
from sqlalchemy.dialects.postgresql import BYTEA
from app.core.database import Base


class Attachment(Base):
    __tablename__ = "attachments"

    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False)
    description = Column(String, nullable=True)
    file = Column(BYTEA, nullable=False)
    file_type = Column(String, nullable=False)
    created_at = Column(DateTime, server_default=func.now())