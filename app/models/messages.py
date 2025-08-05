from sqlalchemy import Column, Integer, ForeignKey, String, DateTime, func
from app.core.database import Base


class Message(Base):
    __tablename__ = 'messages'
    
    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey('conversations.id'))
    sender_id = Column(Integer, ForeignKey('User.id'))
    content = Column(String, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
