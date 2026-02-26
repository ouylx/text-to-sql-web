from fastapi import Request, Response, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from loguru import logger
from typing import Callable, Optional

from app.core.redis_client import cache_get, cache_set
from app.core.security import verify_token
from config import settings


class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        path = request.url.path
        
        if path in ["/", "/docs", "/redoc", "/openapi.json"] or path.startswith("/api/auth") or path.startswith("/api/health"):
            return await call_next(request)
        
        auth_header = request.headers.get("Authorization")
        
        if not auth_header or not auth_header.startswith("Bearer "):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Missing or invalid authorization header"
            )
        
        token = auth_header.split(" ")[1]
        
        try:
            payload = verify_token(token)
            user_id = payload.get("sub")
            
            if not user_id:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid token payload"
                )
            
            cache_key = f"user:{user_id}"
            user_data = await cache_get(cache_key)
            
            if not user_data:
                from app.crud.user import get_user_by_id
                from app.core.database import get_db_context
                
                async with get_db_context() as db:
                    user = await get_user_by_id(db, int(user_id))
                    if not user or not user.is_active:
                        raise HTTPException(
                            status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="User not found or inactive"
                        )
                    
                    user_data = {
                        "id": user.id,
                        "username": user.username,
                        "email": user.email,
                        "is_superuser": user.is_superuser
                    }
                    await cache_set(cache_key, user_data, settings.cache.ttl_session)
            
            request.state.user = user_data
            request.state.user_id = int(user_id)
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Authentication error: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials"
            )
        
        return await call_next(request)
