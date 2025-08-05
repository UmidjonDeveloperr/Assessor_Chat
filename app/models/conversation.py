from sqlalchemy import Column, Integer, ForeignKey, DateTime, func, String, Boolean
from app.core.database import Base


class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, index=True)
    is_group = Column(Boolean, nullable=False, default=False)
    name = Column(String, nullable=True)
    created_at = Column(DateTime, server_default=func.now())

