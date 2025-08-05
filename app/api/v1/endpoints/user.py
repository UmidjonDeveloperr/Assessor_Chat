from fastapi import APIRouter, Form, HTTPException
from fastapi.params import Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.responses import JSONResponse
from app.core.database import get_db
from app.core.security import create_access_token, REFRESH_TOKEN_EXPIRE_TIME
from app.models.user import User
from app.repositories.user import get_user_by_phone_number

user_router = APIRouter(tags=["users"])

@user_router.post("/login")
async def user_login(db: AsyncSession = Depends(get_db), login: str = Form(...), password: str = Form(...)):
    result = await db.execute(select(User).where((User.login == login) & (User.password == password)))
    user_info = result.scalar_one_or_none()

    if user_info:

        user = {
            "sub": user_info.id,
            "login": user_info.login,
            "password": user_info.password,
            "firstname": user_info.firstname,
            "lastname": user_info.lastname
        }
        access_token = create_access_token(
            user
        )

        refresh_token = create_access_token(
            user,
            expire_time=REFRESH_TOKEN_EXPIRE_TIME,
            refresh=True
        )
        return JSONResponse(
            content={
                "message": "Login Successful",
                "user_info": {
                    "user_id": user_info.id,
                    "login": user_info.login,
                    "password": user_info.password,
                    "firstname": user_info.firstname,
                    "lastname": user_info.lastname
                }

            },
            headers={
                "Authorization": f"Bearer {access_token}",
                "X-Refresh-Token": refresh_token
            }
        )
    else:
        raise HTTPException(status_code=401, detail="User is unauthorized")
