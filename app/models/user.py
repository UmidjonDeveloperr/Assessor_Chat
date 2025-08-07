from dataclasses import dataclass
import asyncpg

@dataclass
class Level:
    id: int
    name: str
    status: bool

    @classmethod
    def from_record(cls, record: asyncpg.Record) -> "Level":
        return cls(**dict(record))


@dataclass
class Role:
    id: int
    role: str
    name: str

    @classmethod
    def from_record(cls, record: asyncpg.Record) -> "Role":
        return cls(**dict(record))


@dataclass
class UserGroup:
    id: int
    name: str
    description: str
    parent_id: int
    group_id: int

    @classmethod
    def from_record(cls, record: asyncpg.Record) -> "UserGroup":
        return cls(**dict(record))


@dataclass
class Priority:
    id: int
    name: str
    description: str
    priority_order: int

    @classmethod
    def from_record(cls, record: asyncpg.Record) -> "Priority":
        return cls(**dict(record))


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
    def from_record(cls, record: asyncpg.Record) -> "User":
        return cls(**dict(record))
