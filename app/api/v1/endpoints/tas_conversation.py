import asyncio
import json
import time
from typing import List
from dateutil import parser
from fastapi import APIRouter, HTTPException, Form, UploadFile, File
from fastapi.params import Depends
from starlette import status
from starlette.responses import Response
from starlette.websockets import WebSocket, WebSocketDisconnect
from app.api.v1.schemas.conversation import ConversationRead, ConversationCreateResponse
from app.api.v1.schemas.messages import AllMessagesResponse
from app.api.v1.schemas.user import UserCreateRequest
from app.api.v1.schemas.user import UserCreateResponse
from app.core.database import get_db
from app.db.db_service import DBService
from app.models.attachments import Attachment
from app.models.file_metadata import FileMetadata
from app.repositories.attachments import insert_attachment, download_attachment_by_id, insert_file_metadata, \
    get_file_metadatas
from app.repositories.conversation import get_conversation, insert_conversation_by_user_id, create_conversation, \
    get_groups
from app.repositories.message import insert_messages, retrieve_all_readed_messages, retrieve_all_not_readed_messages, \
    set_is_read_true, retrieve_unreaded_user_messages_count
from app.repositories.user import get_user_by_login, insert_user, get_users

tas_conversation_router = APIRouter(tags=["chat"])

class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[int, dict[int, WebSocket]] = {}
        self.lock = asyncio.Lock()

    async def connect(self, conversation_id:int, user_id: int, websocket: WebSocket):
         await websocket.accept()
         print(f"user_id={user_id} is connected to conversation_id={conversation_id}")
         self.active_connections.setdefault(conversation_id, {})
         self.active_connections[conversation_id][user_id] = websocket

    def disconnect(self, conversation_id:int, user_id: int):
        self.active_connections[conversation_id].pop(user_id, None)

    async def send_message(self, conversation_id: int, sender_id: int, message: str):
        for user_id, ws in self.active_connections[conversation_id].items():
            if user_id != sender_id:
                await ws.send_text(message)

manager = ConnectionManager()


@tas_conversation_router.websocket("/ws/{conversation_id}/{user_id}")
async def ws_conversation(websocket: WebSocket, conversation_id:int, user_id: int, db: DBService = Depends(get_db)):
    await manager.connect(conversation_id, user_id, websocket)
    try:
        while True:
            message = await websocket.receive_text()

            try:
                data = json.loads(message)
                print(f"data received: {data}")
                if data["type"] == "message":
                    try:
                        await insert_messages(db, conversation_id, user_id, data["message"]["content"])
                        #data["message"]["id"] = message_info["id"]
                    except RuntimeError as e:
                        print(f"[User {user_id}] Error inserting message: {e}")
                    await manager.send_message(
                        conversation_id,
                        user_id,
                        json.dumps({
                            "type": "message",
                            "message": data["message"]
                        })
                    )
                    print(f"user_id={user_id} is sent message")
                elif data["type"] == "typing":
                    await manager.send_message(
                        conversation_id,
                        user_id,
                        json.dumps({
                            "type": "typing",
                            "sender_id": user_id,
                            "isTyping": data.get("isTyping", False)
                        })
                    )
                elif data["type"] == "file":
                    print(f"file received: {message}")
                    await manager.send_message(
                        conversation_id,
                        user_id,
                        json.dumps({
                            "type": "file",
                            "message": data["message"],
                        })
                    )
                elif data["type"] == "mark_as_read":
                    print(f"message: {data['last_seen_date']}")
                    iso_dt = parser.isoparse(data["last_seen_date"])
                    naive_dt = iso_dt.replace(tzinfo=None)
                    await set_is_read_true(db, naive_dt)
                    await manager.send_message(
                        conversation_id,
                        user_id,
                        json.dumps({
                            "type": "messages_read",
                            "last_seen_date": data["last_seen_date"],
                        })
                    )
            except json.JSONDecodeError:
                print("Invalid JSON received")
    except WebSocketDisconnect:
        manager.disconnect(conversation_id, user_id)


@tas_conversation_router.post("/user", response_model=UserCreateResponse)
async def create_user(request: UserCreateRequest, db:DBService = Depends(get_db)):
    user_exists = await get_user_by_login(db, request.login, request.password)

    if user_exists:
        raise HTTPException(status_code=400, detail="User already exists")

    user = await insert_user(db, request.model_dump())
    return user

@tas_conversation_router.post("/create-conversation", response_model=ConversationCreateResponse)
async def create_new_conversation(name: str, is_group: bool, db:DBService = Depends(get_db)):
    return await create_conversation(name, is_group, db)

@tas_conversation_router.get("/me", response_model=UserCreateResponse)
async def get_me(login: str, password: str, db: DBService = Depends(get_db)):
    user = await get_user_by_login(db, login, password)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return user

@tas_conversation_router.get("/friends", response_model=List[UserCreateResponse])
async def get_friends(user_id: int, db: DBService = Depends(get_db)):
    users = await get_users(db, user_id)

    if not users:
        raise HTTPException(status_code=404, detail="User not found")

    return users

@tas_conversation_router.get("/groups", response_model=List[ConversationCreateResponse])
async def get_all_groups(db: DBService = Depends(get_db)):
    return await get_groups(db)

@tas_conversation_router.get("/conversation/{user_id}/{friend_id}", response_model=ConversationRead)
async def get_conversation_by_user_id(user_id: int, friend_id: int, db: DBService = Depends(get_db)):
    conversation = await get_conversation(user_id, friend_id, db)
    if not conversation:
        conversation_data = await insert_conversation_by_user_id(user_id, friend_id, db)
        return conversation_data
    return conversation

@tas_conversation_router.get("/attachments/{attachment_id}/download")
async def download_attachment(attachment_id: int, db: DBService = Depends(get_db)):
    attachment = await download_attachment_by_id(attachment_id, db)
    if not attachment:
        raise HTTPException(status_code=404, detail="Attachment not found")
    return Response(
        content=attachment['file'],
        media_type=attachment['file_type'],
        headers={
            "Content-Disposition": f'attachment; filename="attachment_{attachment_id}"'
        }
    )

@tas_conversation_router.post("/file")
async def upload_file(
        conversation_id: int = Form(...),
        sender_id: int = Form(...),
        description: str = Form(None),
        file: UploadFile = File(...),
        db:DBService = Depends(get_db)
):
    file_data = await file.read()
    file_type = file.content_type
    attachment = Attachment(
        conversation_id=conversation_id,
        description=description,
        file=file_data,
        file_type=file_type
    )
    attachment_result = await insert_attachment(attachment, db)

    file_metadata = FileMetadata(
        attachment_id=attachment_result['id'],
        conversation_id=conversation_id,
        sender_id=sender_id,
        file_name=file.filename,
        file_type=file_type,
        description=description,
        file_size=file.size
    )
    file_metadata_result = await insert_file_metadata(file_metadata, db)
    return file_metadata_result

@tas_conversation_router.get("/files")
async def get_all_file_metadata(db: DBService = Depends(get_db)):
    file_metadatas = await get_file_metadatas(db)
    if not file_metadatas:
        raise HTTPException(status_code=404, detail="No file metadata found")
    return file_metadatas

@tas_conversation_router.post("/all-messages")
async def get_all_messages(conversation_id: int, page: int = 1, db: DBService = Depends(get_db)):
    readed_messages = await retrieve_all_readed_messages(db, conversation_id, page)

    not_readed_messages = await retrieve_all_not_readed_messages(db, conversation_id, page)

    if not_readed_messages:
        result = {
            'readed_messages': readed_messages,
            'not_readed_messages': not_readed_messages
        }
        return result

    if not readed_messages:
        raise HTTPException(status_code=404, detail="No messages found")

    result = {
        'readed_messages': readed_messages,
        'not_readed_messages': None
    }
    return result

@tas_conversation_router.get("/readed-messages", response_model=List[AllMessagesResponse])
async def get_all_readed_messages(conversation_id: int, page: int = 1, db: DBService = Depends(get_db)):
    result = await retrieve_all_readed_messages(db, conversation_id, page)
    if not result:
        raise HTTPException(status_code=404, detail="No readed messages found")
    return result

@tas_conversation_router.get("/not_readed-messages", response_model=List[AllMessagesResponse])
async def get_all_not_readed_messages(conversation_id: int, page: int = 1, db: DBService = Depends(get_db)):
    result = await retrieve_all_not_readed_messages(db, conversation_id, page)
    if not result:
        raise HTTPException(status_code=404, detail="No not readed messages found")
    return result

@tas_conversation_router.post("/unreaded-user-messages")
async def get_user_unreaded_messages_count(user_id: int, db: DBService = Depends(get_db)):
    timeout = 30
    start_time = time.time()

    while time.time() - start_time < timeout:
        unreaded_messages = await retrieve_unreaded_user_messages_count(db, user_id)
        if unreaded_messages:
            return unreaded_messages
        await asyncio.sleep(2)

    return Response(status_code=status.HTTP_304_NOT_MODIFIED)