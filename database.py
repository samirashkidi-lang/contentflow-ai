from sqlalchemy import create_engine, Column, String, Integer, DateTime, Text, Boolean, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import uuid

DATABASE_URL = "sqlite:///./contentflow.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id            = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    email         = Column(String, unique=True, index=True)
    password_hash = Column(String)
    name          = Column(String)
    plan          = Column(String, default="starter")
    stripe_customer_id     = Column(String, nullable=True)
    stripe_subscription_id = Column(String, nullable=True)
    is_active     = Column(Boolean, default=True)
    created_at    = Column(DateTime, default=datetime.utcnow)

class Job(Base):
    __tablename__ = "jobs"
    id          = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id     = Column(String)
    job_type    = Column(String)  # blog, social, seo, research
    topic       = Column(String)
    status      = Column(String, default="pending")  # pending, running, done, failed
    result      = Column(Text, nullable=True)
    created_at  = Column(DateTime, default=datetime.utcnow)
    completed_at= Column(DateTime, nullable=True)

class Lead(Base):
    __tablename__ = "leads"
    id           = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    email        = Column(String, unique=True)
    name         = Column(String, nullable=True)
    business     = Column(String, nullable=True)
    website      = Column(String, nullable=True)
    status       = Column(String, default="new")  # new, emailed, replied, converted
    email_count  = Column(Integer, default=0)
    last_emailed = Column(DateTime, nullable=True)
    created_at   = Column(DateTime, default=datetime.utcnow)

class SupportTicket(Base):
    __tablename__ = "support_tickets"
    id         = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id    = Column(String)
    message    = Column(Text)
    response   = Column(Text, nullable=True)
    resolved   = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
