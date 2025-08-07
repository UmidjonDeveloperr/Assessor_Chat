import os
from typing import AsyncGenerator
from dotenv import load_dotenv
from app.db.db_service import DBService

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

db = DBService(DATABASE_URL)

async def get_db() -> AsyncGenerator[DBService, None]:
    yield db





























# engine = create_async_engine(SQLALCHEMY_DATABASE_URL)
# AsyncSessionLocal = sessionmaker(
#     bind=engine,
#     class_=AsyncSession,
#     expire_on_commit=False
# )
#
# Base = declarative_base()
#
# async def get_db():
#     async with AsyncSessionLocal() as db:
#         yield db

