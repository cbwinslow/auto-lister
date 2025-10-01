from sqlalchemy import Column, Integer, String, DateTime, Text, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime
from .settings import get_settings

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    client_id = Column(String(64), unique=True, index=True)
    credits = Column(Integer, default=3)
    created_at = Column(DateTime, default=datetime.utcnow)

class Job(Base):
    __tablename__ = "jobs"
    id = Column(Integer, primary_key=True)
    client_id = Column(String(64), index=True)
    sku = Column(String(64), index=True)
    title = Column(String(160))
    price = Column(String(32))
    status = Column(String(32), default="done")
    out_dir = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

settings = get_settings()
engine = create_engine(settings.DATABASE_URL, future=True)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, future=True)

def init_db() -> None:
    Base.metadata.create_all(engine)
