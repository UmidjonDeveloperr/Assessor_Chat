from dataclasses import dataclass

@dataclass
class User:
    id: int
    login: str
    password: str
    firstname: str
    lastname: str
    level_id: int
    role_id: int
    group_id: int
    priority_id: int
    active: bool

    @classmethod
    def from_record(cls, record):
        return cls(**dict(record))
