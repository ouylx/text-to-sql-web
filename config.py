from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    app_name: str = "Text-to-SQL Agent"
    version: str = "1.0.0"
    debug: bool = True
    
    class Config:
        env_file = ".env"
        case_sensitive = True


class FastAPISettings(BaseSettings):
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = True
    
    class Config:
        env_prefix = "FASTAPI_"
        case_sensitive = True


class MySQLSettings(BaseSettings):
    host: str = "localhost"
    port: int = 3306
    user: str = "root"
    password: str = ""
    database: str = "text_to_sql_db"
    charset: str = "utf8mb4"
    
    @property
    def url(self) -> str:
        return f"mysql+pymysql://{self.user}:{self.password}@{self.host}:{self.port}/{self.database}?charset={self.charset}"
    
    class Config:
        env_prefix = "MYSQL_"
        case_sensitive = True


class RedisSettings(BaseSettings):
    host: str = "localhost"
    port: int = 6379
    db: int = 0
    password: Optional[str] = None
    max_connections: int = 10
    
    @property
    def url(self) -> str:
        if self.password:
            return f"redis://:{self.password}@{self.host}:{self.port}/{self.db}"
        return f"redis://{self.host}:{self.port}/{self.db}"
    
    class Config:
        env_prefix = "REDIS_"
        case_sensitive = True


class QwenSettings(BaseSettings):
    model_name: str = "Qwen/Qwen-7B-Chat"
    model_path: str = "./models/qwen-7b-chat"
    device: str = "cuda"
    max_length: int = 2048
    temperature: float = 0.7
    top_p: float = 0.9
    
    class Config:
        env_prefix = "QWEN_"
        case_sensitive = True


class FAISSSettings(BaseSettings):
    index_path: str = "./data/faiss_index"
    dimension: int = 768
    index_type: str = "IndexFlatIP"
    
    class Config:
        env_prefix = "FAISS_"
        case_sensitive = True


class SecuritySettings(BaseSettings):
    secret_key: str = "your-secret-key-here"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    
    class Config:
        env_prefix = ""
        case_sensitive = True


class CacheSettings(BaseSettings):
    ttl_session: int = 3600
    ttl_schema: int = 86400
    ttl_model_result: int = 1800
    
    class Config:
        env_prefix = "CACHE_TTL_"
        case_sensitive = True


class LoggingSettings(BaseSettings):
    level: str = "INFO"
    log_file: str = "./logs/app.log"
    rotation: str = "10 MB"
    retention: str = "30 days"
    
    class Config:
        env_prefix = "LOG_"
        case_sensitive = True


class MemorySettings(BaseSettings):
    load_threshold: float = 0.8
    max_history: int = 20
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    
    class Config:
        env_prefix = "MEMORY_"
        case_sensitive = True


class Config:
    fastapi: FastAPISettings = FastAPISettings()
    mysql: MySQLSettings = MySQLSettings()
    redis: RedisSettings = RedisSettings()
    qwen: QwenSettings = QwenSettings()
    faiss: FAISSSettings = FAISSSettings()
    security: SecuritySettings = SecuritySettings()
    cache: CacheSettings = CacheSettings()
    logging: LoggingSettings = LoggingSettings()
    memory: MemorySettings = MemorySettings()


settings = Config()
