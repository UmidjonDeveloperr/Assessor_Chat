from app.db.db_service import DBService


async def create_conversation(name: str, is_group: bool, db: DBService):
    query = '''INSERT INTO conversations(name, is_group) VALUES($1, $2) RETURNING *;'''
    result = await db.insert(query, name, is_group)
    conversation = {
        'id': result['id'],
        'name': result['name'],
        'is_group': result['is_group'],
        'created_at': result['created_at']
    }
    return conversation


async def get_groups(db: DBService):
    query = '''SELECT * FROM conversations WHERE is_group = $1;'''
    results = await db.select_all(query, True)
    groups = [
        {
            'id': result['id'],
            'name': result['name'],
            'is_group': result['is_group'],
            'created_at': result['created_at']
        } for result in results
    ]
    return groups


async def get_conversation(user_id: int, friend_id: int, db: DBService):
    sql = '''
        select c.id, is_group, name, c.created_at from conversations c
        join conversation_participants p1 on c.id = p1.conversation_id and p1.user_id = $1
        join conversation_participants p2 on c.id = p2.conversation_id and p2.user_id = $2
        where c.is_group = false
        limit 1
        '''
    result = await db.select(sql, user_id, friend_id)

    if not result:
        return None

    conversation = {
            'id': result['id'],
            'name': result['name'],
            'is_group': result['is_group'],
            'created_at': result['created_at']
        }
    return conversation


async def insert_conversation_by_user_id(user_id: int, friend_id: int, db: DBService):
    query = '''INSERT INTO conversations(is_group) VALUES($1) RETURNING *;'''
    result = await db.insert(query, False)
    conversation = {
        'id': result['id'],
        'name': result['name'],
        'is_group': result['is_group'],
        'created_at': result['created_at']
    }

    query1 = '''INSERT INTO conversation_participants(conversation_id, user_id) VALUES($1, $2) RETURNING *;'''
    await db.insert(query1, conversation['id'], user_id)

    query2 = '''INSERT INTO conversation_participants(conversation_id, user_id) VALUES($1, $2) RETURNING *;'''
    await db.insert(query2, conversation['id'], friend_id)

    return conversation
