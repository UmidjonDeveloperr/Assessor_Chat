from sqlalchemy import select, desc, text
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.messages import Message


async def insert_messages(db: AsyncSession, conversation_id, sender_id, content):
    message = Message(
        conversation_id=conversation_id,
        sender_id=sender_id,
        content=content
    )
    db.add(message)
    await db.commit()
    await db.refresh(message)
    return message

async def get_messages(db: AsyncSession, conversation_id, skip: int = 0, limit: int = 100):
    result = await db.execute(select(Message).filter_by(conversation_id=conversation_id)
                              .order_by(desc(Message.created_at))
                              .offset(skip).limit(limit))
    messages = result.scalars().all()
    return messages

async def retrieve_all_messages(db: AsyncSession, conversation_id: int, page: int = 1):
    skip = (page - 1) * 100
    limit = 100
    sql = text(
        '''
            select 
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
            where m.conversation_id = :conversation_id
            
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
            where f.conversation_id = :conversation_id
            
            order by created_at desc
            offset :skip limit :limit
        '''
    )
    result = await db.execute(sql, {
                                    'conversation_id': conversation_id,
                                    'skip': skip,
                                    'limit': limit
                                    })
    messages = result.fetchall()
    return messages