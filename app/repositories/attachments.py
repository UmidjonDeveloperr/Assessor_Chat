from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.attachments import Attachment
from app.models.file_metadata import FileMetadata


async def insert_attachment(attachment: Attachment, db: AsyncSession):
    db.add(attachment)
    await db.commit()
    await db.refresh(attachment)
    return attachment

async def download_attachment_by_id(attachment_id: int, db: AsyncSession):
    attachment = await db.execute(select(Attachment).where(Attachment.id == attachment_id))
    return attachment.scalar_one_or_none()

async def insert_file_metadata(file_metadata: FileMetadata, db: AsyncSession):
    db.add(file_metadata)
    await db.commit()
    await db.refresh(file_metadata)
    return file_metadata

async def get_file_metadatas(db: AsyncSession):
    result = await db.execute(select(FileMetadata))
    return result.scalars().all()

async def retrieve_all_attachments(db: AsyncSession):
    pass