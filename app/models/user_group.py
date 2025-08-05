from sqlalchemy import Column, Integer, String
from app.core.database import Base


# class UserGroup(Base):
#     __tablename__ = "user_group"
#
#     id = Column(Integer, primary_key=True, index=True)
#     name = Column(String, nullable=False)
#     description = Column(String, nullable=False)
#     parent_id = Column(Integer, nullable=False)
#     group_id = Column(Integer, nullable=False)