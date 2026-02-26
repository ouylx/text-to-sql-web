import redis.asyncio as aioredis
from typing import Optional, Any
import json
from loguru import logger

from config import settings


redis_client: Optional[aioredis.Redis] = None


async def init_redis():
    global redis_client
    
    try:
        redis_client = aioredis.from_url(
            settings.redis.url,
            max_connections=settings.redis.max_connections,
            encoding="utf-8",
            decode_responses=True
        )
        
        await redis_client.ping()
        logger.info("Redis initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize Redis: {str(e)}")
        raise


async def close_redis():
    global redis_client
    
    if redis_client:
        await redis_client.close()
        logger.info("Redis connection closed")


async def get_redis() -> aioredis.Redis:
    if redis_client is None:
        await init_redis()
    return redis_client


async def cache_get(key: str) -> Optional[Any]:
    try:
        client = await get_redis()
        value = await client.get(key)
        if value:
            return json.loads(value)
        return None
    except Exception as e:
        logger.error(f"Redis get error for key {key}: {str(e)}")
        return None


async def cache_set(key: str, value: Any, ttl: Optional[int] = None) -> bool:
    try:
        client = await get_redis()
        serialized_value = json.dumps(value, ensure_ascii=False)
        
        if ttl:
            await client.setex(key, ttl, serialized_value)
        else:
            await client.set(key, serialized_value)
        
        return True
    except Exception as e:
        logger.error(f"Redis set error for key {key}: {str(e)}")
        return False


async def cache_delete(key: str) -> bool:
    try:
        client = await get_redis()
        await client.delete(key)
        return True
    except Exception as e:
        logger.error(f"Redis delete error for key {key}: {str(e)}")
        return False


async def cache_delete_pattern(pattern: str) -> int:
    try:
        client = await get_redis()
        keys = await client.keys(pattern)
        if keys:
            return await client.delete(*keys)
        return 0
    except Exception as e:
        logger.error(f"Redis delete pattern error for {pattern}: {str(e)}")
        return 0


async def cache_exists(key: str) -> bool:
    try:
        client = await get_redis()
        return await client.exists(key) > 0
    except Exception as e:
        logger.error(f"Redis exists error for key {key}: {str(e)}")
        return False


async def cache_increment(key: str, amount: int = 1) -> int:
    try:
        client = await get_redis()
        return await client.incrby(key, amount)
    except Exception as e:
        logger.error(f"Redis increment error for key {key}: {str(e)}")
        return 0


async def cache_get_many(keys: list[str]) -> dict[str, Any]:
    try:
        client = await get_redis()
        values = await client.mget(keys)
        result = {}
        for key, value in zip(keys, values):
            if value:
                result[key] = json.loads(value)
        return result
    except Exception as e:
        logger.error(f"Redis mget error: {str(e)}")
        return {}


async def cache_set_many(mapping: dict[str, Any], ttl: Optional[int] = None) -> bool:
    try:
        client = await get_redis()
        pipe = client.pipeline()
        
        for key, value in mapping.items():
            serialized_value = json.dumps(value, ensure_ascii=False)
            if ttl:
                pipe.setex(key, ttl, serialized_value)
            else:
                pipe.set(key, serialized_value)
        
        await pipe.execute()
        return True
    except Exception as e:
        logger.error(f"Redis mset error: {str(e)}")
        return False
