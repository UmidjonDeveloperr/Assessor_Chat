import logging
import uuid
from datetime import timedelta, datetime
import jwt
from fastapi import HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer
from typing import Annotated
from starlette import status
from app.core.database import get_db
from app.models.user import User
from app.repositories.user import get_user_by_id

JWT_SECRET_KEY = 'nvp5Fgo4JEVxeAaiTRueZ9J17EkQ8pf2'
JWT_ALGORITHM = 'HS256'
ACCESS_TOKEN_EXPIRE_TIME = 120
REFRESH_TOKEN_EXPIRE_TIME = timedelta(days=1)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl='/login')

def create_access_token(user_data: dict, expire_time: timedelta = None, refresh: bool = False):
    if expire_time:
        expire = datetime.now() + expire_time
    else:
        expire = datetime.now() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_TIME)

    payload = {
        "user": user_data,
        "exp": int(expire.timestamp()),
        "jti": str(uuid.uuid4()),
        "refresh": refresh
    }

    token = jwt.encode(
        payload=payload,
        key=JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM
    )

    return token

def decode_token(token):
    try:
        token_data = jwt.decode(
            token,
            key=JWT_SECRET_KEY,
            algorithms=[JWT_ALGORITHM]
        )

        return token_data
    except jwt.InvalidTokenError as e:
        logging.exception(e)
        return None

def decode_expired_token(token):
    try:
        token_data = jwt.decode(
            token=token,
            key=JWT_SECRET_KEY,
            algorithms=[JWT_ALGORITHM],
            options={'verify_exp': False}
        )
        return token_data
    except jwt.InvalidTokenError as e:
        logging.exception(e)
        return None

def get_user_by_token(token):
    payload = decode_token(token)

    if not payload:
        raise HTTPException(status_code=403, detail="Invalid token")
    return payload.get('user')

async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    token_data = decode_token(token)
    if not token_data:
        raise credentials_exception
    user_info = token_data.get('user')
    if not user_info:
        raise credentials_exception

    user = User
    async for db in get_db():
        user = get_user_by_id(db, user_info.get('sub'))
        break
    if not user:
        raise credentials_exception
    return user