# import json
# from typing import List
#
# from fastapi import APIRouter, HTTPException, Form, UploadFile, File
# from fastapi.params import Depends
# from sqlalchemy import select
# from sqlalchemy.ext.asyncio import AsyncSession
# from starlette.responses import Response
# from starlette.websockets import WebSocket, WebSocketDisconnect
#
# from app.api.v1.schemas.attachments import AttachmentCreate, AttachmentReadResponse
# from app.api.v1.schemas.conversation import ConversationRead, ConversationCreateResponse
# from app.api.v1.schemas.messages import AllMessagesResponse
# from app.api.v1.schemas.user import UserCreateRequest
# from app.core.database import get_db
# from app.core.security import get_current_user
# from app.models.attachments import Attachment
# from app.models.conversation import Conversation
# from app.models.file_metadata import FileMetadata
# from app.models.user import User
# from app.repositories.attachments import insert_attachment, download_attachment_by_id, insert_file_metadata, \
#     get_file_metadatas
# from app.repositories.conversation import get_conversation, insert_conversation_by_user_id, create_conversation, \
#     get_groups
# from app.repositories.message import get_messages, insert_messages, retrieve_all_messages
#
# conversation_router = APIRouter(tags=["chat"], dependencies=[Depends(get_current_user)])
#
# class ConnectionManager:
#     def __init__(self):
#         self.active_connections: dict[int, dict[int, WebSocket]] = {}
#
#     async def connect(self, conversation_id:int, user_id: int, websocket: WebSocket):
#          await websocket.accept()
#          self.active_connections.setdefault(conversation_id, {})
#          self.active_connections[conversation_id][user_id] = websocket
#
#     def disconnect(self, conversation_id:int, user_id: int):
#         self.active_connections[conversation_id].pop(user_id, None)
#
#     async def send_message(self, conversation_id: int, sender_id: int, message: str):
#         for user_id, ws in self.active_connections[conversation_id].items():
#             if user_id != sender_id:
#                 await ws.send_text(message)
#
# manager = ConnectionManager()
#
# @conversation_router.websocket("/ws/{conversation_id}/{user_id}")
# async def ws_conversation(websocket: WebSocket, conversation_id:int, user_id: int, db: AsyncSession = Depends(get_db)):
#     await manager.connect(conversation_id, user_id, websocket)
#     try:
#         while True:
#             message = await websocket.receive_text()
#             print(message)
#
#             dto = {"message": {"id": "1753940586659", "conversation_id": 2, "sender_id": 3, "content": "file received",
#                                "timestamp": "2025-07-31T05:43:06.658Z", "type": "text"}}
#             try:
#                 data = json.loads(message)
#                 if data["type"] == "message":
#                     await insert_messages(db, conversation_id, user_id, data["message"]["content"])
#                     await manager.send_message(
#                         conversation_id,
#                         user_id,
#                         json.dumps({
#                             "type": "message",
#                             "message": data["message"]
#                         })
#                     )
#                 elif data["type"] == "typing":
#                     await manager.send_message(
#                         conversation_id,
#                         user_id,
#                         json.dumps({
#                             "type": "typing",
#                             "sender_id": user_id,
#                             "isTyping": data.get("isTyping", False)
#                         })
#                     )
#                 elif data["type"] == "file":
#                     await manager.send_message(
#                         conversation_id,
#                         user_id,
#                         json.dumps({
#                             "type": "file",
#                             "message": data["metadata"],
#                         })
#                     )
#             except json.JSONDecodeError:
#                 print("Invalid JSON received")
#     except WebSocketDisconnect:
#         manager.disconnect(conversation_id, user_id)
#
#
# @conversation_router.post("/user")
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
# @conversation_router.post("/create-conversation", response_model=ConversationCreateResponse)
# async def create_new_conversation(name: str, is_group: bool, db:AsyncSession = Depends(get_db)):
#     return await create_conversation(name, is_group, db)
#
#
# @conversation_router.get("/me")
# async def get_me(phone_number: str, db: AsyncSession = Depends(get_db)):
#     result = await db.execute(select(User).where(User.phone_number == phone_number))
#     user = result.scalar_one_or_none()
#
#     if not user:
#         raise HTTPException(status_code=404, detail="User not found")
#
#     return user
#
# @conversation_router.get("/friends")
# async def get_friends(db: AsyncSession = Depends(get_db)):
#     result = await db.execute(select(User))
#     users = result.scalars().all()
#
#     if not users:
#         raise HTTPException(status_code=404, detail="User not found")
#
#     return users
#
# @conversation_router.get("/groups", response_model=List[ConversationCreateResponse])
# async def get_all_groups(db: AsyncSession = Depends(get_db)):
#     return await get_groups(db)
#
# @conversation_router.get("/conversation/{user_id}/{friend_id}", response_model=ConversationRead)
# async def get_conversation_by_user_id(user_id: int, friend_id: int, db: AsyncSession = Depends(get_db)):
#     conversation = await get_conversation(user_id, friend_id, db)
#     if not conversation:
#         conversation_data = await insert_conversation_by_user_id(user_id, friend_id, db)
#         return conversation_data
#     return conversation
#
# @conversation_router.get("/messages")
# async def get_all_messages(conversation_id:int, skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)):
#     messages = await get_messages(db, conversation_id, skip, limit)
#     if not messages:
#         raise HTTPException(status_code=404, detail="No messages found")
#     return messages
#
# @conversation_router.post("/attachment", response_model=AttachmentReadResponse)
# async def insert_new_attachment(
#         message_id: int = Form(...),
#         description: str = Form(None),
#         file: UploadFile = File(...),
#         db:AsyncSession = Depends(get_db)
# ):
#     file_data = await file.read()
#     file_type = file.content_type
#     attachment = Attachment(
#         message_id=message_id,
#         description=description,
#         file=file_data,
#         file_type=file_type
#     )
#     return await insert_attachment(attachment, db)
#
# @conversation_router.get("/attachments/{attachment_id}/download")
# async def download_attachment(attachment_id: int, db: AsyncSession = Depends(get_db)):
#     attachment = await download_attachment_by_id(attachment_id, db)
#     if not attachment:
#         raise HTTPException(status_code=404, detail="Attachment not found")
#     return Response(
#         content=attachment.file,
#         media_type=attachment.file_type,
#         headers={
#             "Content-Disposition": f'attachment; filename="attachment_{attachment_id}"'
#         }
#     )
#
# @conversation_router.post("/file")
# async def upload_file(
#         conversation_id: int = Form(...),
#         sender_id: int = Form(...),
#         description: str = Form(None),
#         file: UploadFile = File(...),
#         db:AsyncSession = Depends(get_db)
# ):
#     file_data = await file.read()
#     file_type = file.content_type
#     attachment = Attachment(
#         conversation_id=conversation_id,
#         description=description,
#         file=file_data,
#         file_type=file_type
#     )
#     await insert_attachment(attachment, db)
#
#     file_metadata = FileMetadata(
#         attachment_id=attachment.id,
#         conversation_id=conversation_id,
#         sender_id=sender_id,
#         file_name=file.filename,
#         file_type=file_type,
#         description=description,
#         file_size=file.size
#     )
#     await insert_file_metadata(file_metadata, db)
#     return file_metadata
#
# @conversation_router.get("/files")
# async def get_all_file_metadata(db: AsyncSession = Depends(get_db)):
#     file_metadatas = await get_file_metadatas(db)
#     if not file_metadatas:
#         raise HTTPException(status_code=404, detail="No file metadata found")
#     return file_metadatas
#
# @conversation_router.post("/all-messages", response_model=List[AllMessagesResponse])
# async def get_all_messages(conversation_id: int, page: int = 1, db: AsyncSession = Depends(get_db)):
#     return await retrieve_all_messages(db, conversation_id, page)