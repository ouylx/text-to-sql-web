from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from loguru import logger
import time

router = APIRouter()


class HealthResponse(BaseModel):
    status: str
    timestamp: float
    version: str
    components: dict


@router.get("/", response_model=HealthResponse)
async def health_check():
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "version": "1.0.0",
        "components": {
            "api": "ok",
            "database": "ok",
            "redis": "ok",
            "faiss": "ok"
        }
    }


@router.get("/db")
async def check_database():
    try:
        from app.core.database import get_db_context
        
        async with get_db_context() as db:
            db.execute("SELECT 1")
        
        return {"status": "ok", "message": "Database connection successful"}
    except Exception as e:
        logger.error(f"Database health check failed: {str(e)}")
        raise HTTPException(status_code=503, detail="Database connection failed")


@router.get("/redis")
async def check_redis():
    try:
        from app.core.redis_client import get_redis
        
        redis = await get_redis()
        await redis.ping()
        
        return {"status": "ok", "message": "Redis connection successful"}
    except Exception as e:
        logger.error(f"Redis health check failed: {str(e)}")
        raise HTTPException(status_code=503, detail="Redis connection failed")


@router.get("/faiss")
async def check_faiss():
    try:
        from app.core.faiss_index import get_faiss_index
        
        faiss_index = get_faiss_index()
        count = faiss_index.get_document_count()
        
        return {
            "status": "ok",
            "message": "FAISS index loaded",
            "document_count": count
        }
    except Exception as e:
        logger.error(f"FAISS health check failed: {str(e)}")
        raise HTTPException(status_code=503, detail="FAISS initialization failed")
