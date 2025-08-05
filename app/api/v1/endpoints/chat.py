import json
from fastapi import WebSocket, WebSocketDisconnect, Depends, HTTPException, APIRouter
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.v1.schemas.user import UserCreateRequest
from app.core.database import get_db
from app.models.conversation_chat import ConversationChat
from app.models.user import User
from app.repositories.message import insert_messages, get_messages

chat_router = APIRouter(tags=["chat"])
#
# class ConnectionManager:
#     def __init__(self):
#         self.active_connections: dict[int, dict[int, WebSocket]] = {}
#
#     async def connect(self, conversation_id:int, user_id: int, websocket: WebSocket):
#         await websocket.accept()
#         self.active_connections.setdefault(conversation_id, {})
#         self.active_connections[conversation_id][user_id] = websocket
#
#     def disconnect(self, conversation_id:int, user_id: int):
#         self.active_connections[conversation_id].pop(user_id, None)
#
#     async def send_to_other(self, conversation_id: int, sender_id: int, message: str):
#         for user_id, ws in self.active_connections[conversation_id].items():
#             if user_id != sender_id:
#                 await ws.send_text(message)
#
# manager = ConnectionManager()
#
#
# @chat_router.websocket("/ws/{conversation_id}/{user_id}")
# async def chat(websocket: WebSocket, conversation_id:int, user_id:int, db: AsyncSession = Depends(get_db)):
#     await manager.connect(conversation_id, user_id, websocket)
#     try:
#         while True:
#             message = await websocket.receive_text()
#             #print(f"Received message: {message}")
#             try:
#                 data = json.loads(message)
#                 if data.get("type") == "message":
#                     await insert_messages(db, conversation_id, user_id, data["message"]["content"])
#
#                     await manager.send_to_other(
#                         conversation_id,
#                         user_id,
#                         json.dumps({
#                             "type": "message",
#                             "message": data["message"]
#                         })
#                     )
#                 elif data.get("type") == "typing":
#                     await manager.send_to_other(
#                         conversation_id,
#                         user_id,
#                         json.dumps({
#                             "type": "typing",
#                             "sender_id": user_id,
#                             "isTyping": data.get("isTyping", False)
#                         })
#                     )
#             except json.JSONDecodeError:
#                 print("Invalid JSON received")
#             #print("Message sent")
#     except WebSocketDisconnect:
#         manager.disconnect(conversation_id, user_id)

# @chat_router.post("/user")
# async def create_user(request: UserCreateRequest, db:AsyncSession = Depends(get_db)):
#     result = await db.execute(select(User).where((User.username == request.username)
#                                                       & (User.phone_number == request.phone_number)))
#     user_exists = result.scalar_one_or_none()
#
#     if user_exists:
#         raise HTTPException(status_code=400, detail="User already exists")
#
#     user = User(**request.dict())
#     db.add(user)
#     await db.commit()
#     await db.refresh(user)
#     return user
#
# @chat_router.get("/me")
# async def get_me(phone_number: str, db: AsyncSession = Depends(get_db)):
#     result = await db.execute(select(User).where(User.phone_number == phone_number))
#     user = result.scalar_one_or_none()
#
#     if not user:
#         raise HTTPException(status_code=404, detail="User not found")
#
#     return user
#
# @chat_router.get("/friends")
# async def get_friends(db: AsyncSession = Depends(get_db)):
#     result = await db.execute(select(User))
#     users = result.scalars().all()
#
#     if not users:
#         raise HTTPException(status_code=404, detail="User not found")
#
#     return users

# @chat_router.get("/conversation/{user_id}/{friend_id}")
# async def get_conversation(user_id: int, friend_id: int, db: AsyncSession = Depends(get_db)):
#     result = await db.execute(select(ConversationChat).where(((ConversationChat.user1_id == user_id)
#                                                          & (ConversationChat.user2_id == friend_id))
#                                                          | ((ConversationChat.user2_id == user_id)
#                                                          & (ConversationChat.user1_id == friend_id))))
#     conversation = result.scalar_one_or_none()
#
#     if not conversation:
#         conversation_data = ConversationChat(
#             user1_id=user_id,
#             user2_id=friend_id
#         )
#         db.add(conversation_data)
#         await db.commit()
#         await db.refresh(conversation_data)
#         return conversation_data
#
#     return conversation
#
# @chat_router.get("/messages")
# async def get_all_messages(conversation_id:int, skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)):
#     messages = await get_messages(db, conversation_id, skip, limit)
#     if not messages:
#         raise HTTPException(status_code=404, detail="No messages found")
#     return messages