from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from loguru import logger
from typing import Callable
import time

from app.core.redis_client import cache_get, cache_set, cache_exists
from config import settings


class RedisMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        start_time = time.time()
        
        session_id = request.headers.get("X-Session-ID") or request.cookies.get("session_id")
        
        if session_id:
            cache_key = f"session:{session_id}"
            
            if not await cache_exists(cache_key):
                session_data = {
                    "created_at": time.time(),
                    "last_accessed": time.time(),
                    "request_count": 0
                }
                await cache_set(cache_key, session_data, settings.cache.ttl_session)
                logger.debug(f"Created new session: {session_id}")
            else:
                session_data = await cache_get(cache_key)
                if session_data:
                    session_data["last_accessed"] = time.time()
                    session_data["request_count"] = session_data.get("request_count", 0) + 1
                    await cache_set(cache_key, session_data, settings.cache.ttl_session)
        
        response = await call_next(request)
        
        process_time = time.time() - start_time
        response.headers["X-Process-Time"] = str(process_time)
        
        return response
