from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from contextlib import contextmanager
from db.models import Base
from config import get_settings

settings = get_settings()

class DatabaseManager:
    def __init__(self, db_url: str = settings.database_url):
        # SQLAlchemy doesn't support 'postgresql+asyncpg://' for sync create_engine
        # We transform the URL if it's meant for async to use psycopg2 for the sync engine
        sync_url = db_url.replace("+asyncpg", "") if "postgresql" in db_url else db_url
        
        connect_args = {"check_same_thread": False} if "sqlite" in sync_url else {}
        
        self.engine = create_engine(sync_url, connect_args=connect_args)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        
    def init_db(self):
        Base.metadata.create_all(bind=self.engine)

    @contextmanager
    def get_session(self):
        session = self.SessionLocal()
        try:
            yield session
        finally:
            session.close()

db_manager = DatabaseManager()
