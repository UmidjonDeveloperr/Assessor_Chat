from sqlalchemy import Column, Integer, String, func, DateTime, ForeignKey
from app.core.database import Base


class FileMetadata(Base):
    __tablename__ = "file_metadata"

    id = Column(Integer, primary_key=True, index=True)
    attachment_id = Column(Integer, ForeignKey("attachments.id", ondelete="CASCADE"),  nullable=False)
    conversation_id = Column(Integer, ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False)
    sender_id = Column(Integer, ForeignKey("User.id", ondelete="CASCADE"), nullable=False)
    file_name = Column(String, nullable=True)
    file_type = Column(String, nullable=False)
    description = Column(String, nullable=True)
    file_size = Column(Integer, nullable=True)
    created_at = Column(DateTime, server_default=func.now())