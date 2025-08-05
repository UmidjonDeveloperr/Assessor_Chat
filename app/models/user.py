from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from app.core.database import Base

class Level(Base):
    __tablename__ = "level"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    status = Column(Boolean, nullable=False)

class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, index=True)
    role = Column(String, nullable=False)
    name = Column(String, nullable=False)

class UserGroup(Base):
    __tablename__ = "user_group"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(String, nullable=False)
    parent_id = Column(Integer, nullable=False)
    group_id = Column(Integer, nullable=False)

class Priority(Base):
    __tablename__ = "priority"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(String, nullable=False)
    priority_order = Column(Integer, nullable=False)

class User(Base):
    __tablename__ = "User"

    id = Column(Integer, primary_key=True, index=True)
    login = Column(String, nullable=False)
    password = Column(String, nullable=False)
    firstname = Column(String, nullable=False)
    lastname = Column(String, nullable=False)
    level_id = Column(Integer, ForeignKey("level.id", ondelete="CASCADE"), nullable=False)
    role_id = Column(Integer, nullable=False)
    group_id = Column(Integer, nullable=False)
    priority_id = Column(Integer, nullable=False)
    active = Column(Boolean, nullable=False)