from datetime import datetime

from app.db.db_service import DBService


async def insert_messages(db: DBService, conversation_id, sender_id, content):
    query = '''INSERT INTO messages(conversation_id, sender_id, content) VALUES($1, $2, $3) RETURNING *'''
    result = await db.insert(query, conversation_id, sender_id, content)
    message = {
        'id': result['id'],
        'conversation_id': result['conversation_id'],
        'sender_id': result['sender_id'],
        'content': result['content'],
        'created_at': result['created_at']
    }
    return message

async def retrieve_all_readed_messages(db: DBService, conversation_id: int, page: int = 1):
    skip = (page - 1) * 100
    limit = 100
    query = '''select 
                'message' as type, 
                m.id, 
                m.conversation_id,
                null as attachment_id,
                m.sender_id, 
                m.content, 
                null as file_name,
                null as file_type,
                null as description,
                null as file_size,
                m.is_read,
                m.created_at
            from messages m
            where m.conversation_id = $1 and m.is_read = TRUE
            
            union all
            
            select 
                'file' as type,
                f.id, 
                f.conversation_id,
                f.attachment_id,
                f.sender_id,
                null as content,
                f.file_name, 
                f.file_type, 
                f.description, 
                f.file_size,
                f.is_read,
                f.created_at
            from file_metadata f
            where f.conversation_id = $2 and f.is_read = TRUE
            
            order by created_at desc
            offset $3 limit $4
        '''

    results = await db.select_all(query, conversation_id, conversation_id, skip, limit)

    if not results:
        return None

    messages = [
        {
            'type': result['type'],
            'id': result['id'],
            'conversation_id': result['conversation_id'],
            'attachment_id': result['attachment_id'] if result['attachment_id'] else None,
            'sender_id': result['sender_id'],
            'content': result['content'] if result['content'] else None,
            'file_name': result['file_name'] if result['file_name'] else None,
            'file_type': result['file_type']  if result['file_type'] else None,
            'description': result['description'] if result['description'] else None,
            'file_size': result['file_size'] if result['file_size'] else None,
            'is_read': result['is_read'],
            'created_at': result['created_at']
        } for result in results
    ]
    return messages

async def retrieve_all_not_readed_messages(db: DBService, conversation_id: int, page: int = 1):
    skip = (page - 1) * 100
    limit = 100
    query = '''select 
                'message' as type, 
                m.id, 
                m.conversation_id,
                null as attachment_id,
                m.sender_id, 
                m.content, 
                null as file_name,
                null as file_type,
                null as description,
                null as file_size,
                m.is_read,
                m.created_at
            from messages m
            where m.conversation_id = $1 and m.is_read = FALSE

            union all

            select 
                'file' as type,
                f.id, 
                f.conversation_id,
                f.attachment_id,
                f.sender_id,
                null as content,
                f.file_name, 
                f.file_type, 
                f.description, 
                f.file_size,
                f.is_read,
                f.created_at
            from file_metadata f
            where f.conversation_id = $2 and f.is_read = FALSE

            order by created_at asc
            offset $3 limit $4
        '''

    results = await db.select_all(query, conversation_id, conversation_id, skip, limit)

    if not results:
        return None

    messages = [
        {
            'type': result['type'],
            'id': result['id'],
            'conversation_id': result['conversation_id'],
            'attachment_id': result['attachment_id'] if result['attachment_id'] else None,
            'sender_id': result['sender_id'],
            'content': result['content'] if result['content'] else None,
            'file_name': result['file_name'] if result['file_name'] else None,
            'file_type': result['file_type'] if result['file_type'] else None,
            'description': result['description'] if result['description'] else None,
            'file_size': result['file_size'] if result['file_size'] else None,
            'is_read': result['is_read'],
            'created_at': result['created_at']
        } for result in results
    ]
    return messages


async def set_is_read_true(db: DBService, last_seen_date: datetime):
    if not last_seen_date:
        return None

    query = f'''UPDATE messages SET is_read = TRUE WHERE created_at <= $1 RETURNING *'''
    await db.update(query, last_seen_date)
    return last_seen_date

async def retrieve_unreaded_user_messages_count(db: DBService, user_id: int):
    query = '''SELECT conversation_id, COUNT(*) as unreaded_messages FROM messages 
            WHERE is_read = FALSE AND sender_id != $1 GROUP BY conversation_id'''
    results = await db.select_all(query, user_id)
    if not results:
        return None
    unreaded_messages = [
        {
            'conversation_id': result['conversation_id'],
            'unreaded_messages': result['unreaded_messages']
        } for result in results
    ]
    return unreaded_messages