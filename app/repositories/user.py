from app.db.db_service import DBService
from app.repositories.conversation import get_conversation


async def get_user_by_login(db: DBService, login: str, password: str):
    query = '''SELECT id, login, password, firstname, lastname, active 
            FROM "User" WHERE login = $1 AND password = $2'''
    result = await db.select(query, login, password)

    if not result:
        return None

    user = {
        'id': result[0],
        'login': result[1],
        'password': result[2],
        'firstname': result[3],
        'lastname': result[4],
        'active': result[5]
    }
    return user

async def insert_user(db: DBService, user: dict):
    query = '''INSERT INTO "User" (login, password, firstname, lastname, active)
                VALUES ($1, $2, $3, $4, $5) RETURNING *'''
    result = await db.insert(query, user['login'], user['password'], user['firstname'], user['lastname'], user['active'])
    user = {
        'id': result['id'],
        'login': result['login'],
        'password': result['password'],
        'firstname': result['firstname'],
        'lastname': result['lastname'],
        'active': result['active']
    }
    return user

async def get_users(db: DBService, user_id: int):
    query = '''SELECT id, login, password, firstname, lastname, active FROM "User" WHERE id != $1'''
    results = await db.select_all(query, user_id)
    friends = []

    for result in results:
        conversation = await get_conversation(user_id, result['id'], db)
        friend = {
            'id': result[0],
            'login': result[1],
            'password': result[2],
            'firstname': result[3],
            'lastname': result[4],
            'active': result[5],
            'conversation_id': conversation['id'] if conversation else None
        }
        friends.append(friend)
    return friends

async def get_user_by_id(db: DBService, user_id: int):
    query = '''SELECT id, login, password, firstname, lastname, active FROM "User" WHERE id = $1'''
    result = await db.select(query, user_id)
    user = {
        'id': result[0],
        'login': result[1],
        'password': result[2],
        'firstname': result[3],
        'lastname': result[4],
        'active': result[5]
    }
    return user