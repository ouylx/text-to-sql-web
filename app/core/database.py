from sqlalchemy import create_engine, MetaData
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from contextlib import asynccontextmanager
from loguru import logger

from config import settings


engine = None
SessionLocal = None
Base = declarative_base()


async def init_db():
    global engine, SessionLocal
    
    try:
        engine = create_engine(
            settings.mysql.url,
            pool_pre_ping=True,
            pool_size=5,
            max_overflow=10,
            echo=settings.debug
        )
        
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        
        from app.models import user, conversation, sql_history, annotation
        
        Base.metadata.create_all(bind=engine)
        
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {str(e)}")
        raise


async def close_db():
    global engine
    
    if engine:
        engine.dispose()
        logger.info("Database connection closed")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@asynccontextmanager
async def get_db_context():
    db = SessionLocal()
    try:
        yield db
        await db.commit()
    except Exception as e:
        await db.rollback()
        raise
    finally:
        db.close()
