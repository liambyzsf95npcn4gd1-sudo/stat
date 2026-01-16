from app.core.config import settings

print(f"Vector DB Path: {settings.VECTOR_DB_PATH}")
print(f"Data Storage Path: {settings.DATA_STORAGE_PATH}")
print(f"LLM Provider: {settings.LLM_PROVIDER}")
print(f"Database URL: {settings.DATABASE_URL}")

import os
print(f"Vector DB exists: {os.path.exists(settings.VECTOR_DB_PATH)}")
print(f"Data Storage exists: {os.path.exists(settings.DATA_STORAGE_PATH)}")
