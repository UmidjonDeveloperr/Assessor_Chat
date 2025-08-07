from app.db.db_service import DBService
from app.models.attachments import Attachment
from app.models.file_metadata import FileMetadata


async def insert_attachment(attachment: Attachment, db: DBService):
    query = '''INSERT INTO attachments (conversation_id, description, file, file_type) 
               VALUES ($1, $2, $3, $4) RETURNING *'''
    result = await db.insert(query, attachment.conversation_id, attachment.description,
                                    attachment.file, attachment.file_type)
    attachment_result = {
        'id': result['id'],
        'conversation_id': result['conversation_id'],
        'description': result['description'] if result['description'] else None,
        'file': result['file'],
        'file_type': result['file_type'],
        'created_at': result['created_at']
    }
    return attachment_result

async def download_attachment_by_id(attachment_id: int, db: DBService):
    query = '''SELECT * FROM attachments WHERE attachments.id = $1'''
    result = await db.select(query, attachment_id)

    if not result:
        return None

    attachment = {
        'id': result['id'],
        'conversation_id': result['conversation_id'],
        'description': result['description'] if result['description'] else None,
        'file': result['file'],
        'file_type': result['file_type'],
        'created_at': result['created_at']
    }
    return attachment

async def insert_file_metadata(file_metadata: FileMetadata, db: DBService):
    query = '''INSERT INTO file_metadata (attachment_id, conversation_id, sender_id, file_name,
               file_type, description, file_size) VALUES ($1, $2, $3, $4, $5, $6, $7) RETURNING *'''
    result = await db.insert(query, file_metadata.attachment_id, file_metadata.conversation_id,
                                         file_metadata.sender_id, file_metadata.file_name,
                                         file_metadata.file_type, file_metadata.description,
                                         file_metadata.file_size)
    file_metadata_result = {
        'id': result['id'],
        'attachment_id': result['attachment_id'],
        'conversation_id': result['conversation_id'],
        'sender_id': result['sender_id'],
        'file_name': result['file_name'],
        'file_type': result['file_type'],
        'description': result['description'],
        'file_size': result['file_size'],
        'created_at': result['created_at']
    }
    return file_metadata_result

async def get_file_metadatas(db: DBService):
    query = '''SELECT * FROM file_metadata'''
    results = await db.select_all(query)
    file_metadatas = [
        {
            'id': result['id'],
            'attachment_id': result['attachment_id'],
            'conversation_id': result['conversation_id'],
            'sender_id': result['sender_id'],
            'file_name': result['file_name'],
            'file_type': result['file_type'],
            'description': result['description'],
            'file_size': result['file_size'],
            'created_at': result['created_at']
        } for result in results
    ]
    return file_metadatas