from pydantic import BaseModel


# class UserCreateRequest(BaseModel):
#     username: str
#     phone_number: str
#
#     class Config:
#         from_attributes = True

class UserCreateRequest(BaseModel):
    login: str
    password: str
    firstname: str
    lastname: str
    # level_id: int
    # role_id: int
    # group_id: int
    # priority_id: int
    active: bool

    class Config:
        from_attributes = True

class UserCreateResponse(BaseModel):
    id: int
    login: str
    password: str
    firstname: str
    lastname: str
    # level_id: int
    # role_id: int
    # group_id: int
    # priority_id: int
    active: bool
    conversation_id: int | None = None

    class Config:
        from_attributes = True