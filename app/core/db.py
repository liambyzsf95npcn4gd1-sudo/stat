from sqlmodel import SQLModel, create_engine, Session
from app.core.config import settings

# check_same_thread=False is needed for SQLite when using multiple threads (FastAPI)
# WAL mode is often recommended for concurrency but default is usually okay for MVP
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=settings.DEBUG
)

def init_db():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session
