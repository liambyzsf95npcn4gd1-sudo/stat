import os
import aiofiles
from uuid import UUID
from fastapi import UploadFile
from app.core.config import settings

class FileStorageService:
    @staticmethod
    async def save_upload(file: UploadFile, doc_id: UUID) -> str:
        """
        Saves an uploaded file to disk.
        Returns the absolute file path.
        """
        filename = f"{doc_id}_{file.filename}"
        file_path = os.path.join(settings.DATA_STORAGE_PATH, filename)

        async with aiofiles.open(file_path, 'wb') as out_file:
            while content := await file.read(1024 * 1024):  # 1MB chunks
                await out_file.write(content)

        return file_path

    @staticmethod
    async def read_file(file_path: str) -> str:
        """
        Reads text content from a file path.
        Assumes text/utf-8 for MVP.
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        async with aiofiles.open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            return await f.read()
