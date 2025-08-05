from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from app.core.database import Base


class UserTas(Base):
    __tablename__ = "user"

    id = Column(Integer, primary_key=True, index=True)
    login = Column(String, nullable=False)
    password = Column(String, nullable=False)
    firstname = Column(String, nullable=False)
    lastname = Column(String, nullable=False)
    level_id = Column(Integer, ForeignKey("level.id", ondelete="CASCADE"), nullable=False)
    role_id = Column(Integer, ForeignKey("roles.id", ondelete="CASCADE"), nullable=False)
    group_id = Column(Integer, ForeignKey("user_group.id", ondelete="CASCADE"), nullable=False)
    priority_id = Column(Integer, ForeignKey("priority.id"), nullable=False)
    active = Column(Boolean, nullable=False)