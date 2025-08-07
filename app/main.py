from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from starlette.middleware.cors import CORSMiddleware
#from app.api.v1.endpoints.conversation import conversation_router
from app.api.v1.endpoints.tas_conversation import tas_conversation_router
from app.api.v1.endpoints.user import user_router
from app.core.database import get_db, db
from app.db.db_service import DBService

#from app.core.database import Base, engine


# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     async with engine.begin() as conn:
#         await conn.run_sync(Base.metadata.create_all)
#     yield
#     await engine.dispose()

app = FastAPI(
    title="Fido Chat API",
    description="API conversation",
    version="1.0.0",
    #lifespan=lifespan
)

@app.on_event("startup")
async def startup():
    await db.connect()

@app.on_event("shutdown")
async def shutdown():
    await db.disconnect()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8055"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["authorization", "x-refresh-token"]
)

# app.include_router(conversation_router)
app.include_router(user_router)

app.include_router(tas_conversation_router)