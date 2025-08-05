from pydantic import BaseModel


class UserTasCreateRequest(BaseModel):
    login: str
    password: str

    class Config:
        from_attributes = True