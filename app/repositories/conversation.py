from sqlalchemy import text, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.conversation import Conversation
from app.models.conversation_participants import ConversationParticipant


async def create_conversation(name: str, is_group: bool, db: AsyncSession):
    conversation = Conversation(name=name, is_group=is_group)
    db.add(conversation)
    await db.commit()
    await db.refresh(conversation)
    return conversation

async def get_groups(db: AsyncSession):
    result = await db.execute(select(Conversation).filter_by(is_group=True))
    groups = result.scalars().all()
    return groups

async def get_conversation(user_id: int, friend_id: int, db: AsyncSession):
    sql = text(
        '''
        select c.id, is_group, name, c.created_at from conversations c
        join conversation_participants p1 on c.id = p1.conversation_id and p1.user_id = :user_id
        join conversation_participants p2 on c.id = p2.conversation_id and p2.user_id = :friend_id
        where c.is_group = false
        limit 1
        '''
    )
    result = await db.execute(sql, {"user_id": user_id, "friend_id": friend_id})
    conversation = result.fetchone()
    return conversation

async def insert_conversation_by_user_id(user_id: int, friend_id: int, db: AsyncSession):
    conversation = Conversation(is_group=False)
    db.add(conversation)
    await db.commit()
    await db.refresh(conversation)

    user = ConversationParticipant(conversation_id=conversation.id, user_id=user_id)
    db.add(user)
    await db.commit()
    await db.refresh(user)

    friend = ConversationParticipant(conversation_id=conversation.id, user_id=friend_id)
    db.add(friend)
    await db.commit()
    await db.refresh(friend)

    return conversation