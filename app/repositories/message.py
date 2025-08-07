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


# async def get_messages(db: AsyncSession, conversation_id, skip: int = 0, limit: int = 100):
#     result = await db.execute(select(Message).filter_by(conversation_id=conversation_id)
#                               .order_by(desc(Message.created_at))
#                               .offset(skip).limit(limit))
#     messages = result.scalars().all()
#     return messages

async def retrieve_all_messages(db: DBService, conversation_id: int, page: int = 1):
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
                m.created_at
            from messages m
            where m.conversation_id = $1
            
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
                f.created_at
            from file_metadata f
            where f.conversation_id = $2
            
            order by created_at desc
            offset $3 limit $4
        '''

    results = await db.select_all(query, conversation_id, conversation_id, skip, limit)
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
            'created_at': result['created_at']
        } for result in results
    ]
    return messages
