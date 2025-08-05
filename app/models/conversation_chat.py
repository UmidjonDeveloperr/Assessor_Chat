# from sqlalchemy import Column, Integer, ForeignKey, DateTime, func
# from app.core.database import Base
#
#
# class ConversationChat(Base):
#     __tablename__ = 'conversation_chats'
#
#     id = Column(Integer, primary_key=True, index=True)
#     user1_id = Column(Integer, ForeignKey('users.id'))
#     user2_id = Column(Integer, ForeignKey('users.id'))
#     created_at = Column(DateTime, server_default=func.now())
#     #
#     # user1 = relationship('User', back_populates='conversations')
#     # user2 = relationship('User', back_populates='conversations')
