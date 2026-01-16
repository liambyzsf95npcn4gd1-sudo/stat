from app.core.db import init_db
from app.models.task import Task
from app.models.document import Document

try:
    init_db()
    print("Database initialized successfully.")
except Exception as e:
    print(f"Database initialization failed: {e}")
