from typing import List, Dict, Optional, Any
from sentence_transformers import SentenceTransformer
import numpy as np
from loguru import logger

from app.core.faiss_index import get_faiss_index
from config import settings


class MemoryManager:
    def __init__(self):
        self.embedding_model = None
        self.faiss_index = None
        self._load_embedding_model()
    
    def _load_embedding_model(self):
        try:
            self.embedding_model = SentenceTransformer(settings.memory.embedding_model)
            self.faiss_index = get_faiss_index()
            logger.info(f"Loaded embedding model: {settings.memory.embedding_model}")
        except Exception as e:
            logger.error(f"Failed to load embedding model: {str(e)}")
            raise
    
    def encode_text(self, text: str) -> np.ndarray:
        if self.embedding_model is None:
            self._load_embedding_model()
        
        embedding = self.embedding_model.encode(text, convert_to_numpy=True)
        return embedding.astype(np.float32)
    
    def encode_texts(self, texts: List[str]) -> np.ndarray:
        if self.embedding_model is None:
            self._load_embedding_model()
        
        embeddings = self.embedding_model.encode(texts, convert_to_numpy=True)
        return embeddings.astype(np.float32)
    
    def add_memory(self, text: str, metadata: Optional[Dict[str, Any]] = None) -> bool:
        try:
            embedding = self.encode_text(text)
            
            memory_entry = {
                "text": text,
                "metadata": metadata or {}
            }
            
            import json
            document = json.dumps(memory_entry, ensure_ascii=False)
            
            self.faiss_index.add_documents(embedding.reshape(1, -1), [document])
            
            logger.debug(f"Added memory: {text[:50]}...")
            return True
        except Exception as e:
            logger.error(f"Failed to add memory: {str(e)}")
            return False
    
    def add_memories(self, memories: List[Dict[str, Any]]) -> int:
        try:
            texts = [mem["text"] for mem in memories]
            embeddings = self.encode_texts(texts)
            
            import json
            documents = [json.dumps(mem, ensure_ascii=False) for mem in memories]
            
            self.faiss_index.add_documents(embeddings, documents)
            
            logger.info(f"Added {len(memories)} memories")
            return len(memories)
        except Exception as e:
            logger.error(f"Failed to add memories: {str(e)}")
            return 0
    
    def retrieve_memories(self, query: str, k: int = 5, threshold: Optional[float] = None) -> List[Dict[str, Any]]:
        try:
            query_embedding = self.encode_text(query)
            
            if threshold:
                results = self.faiss_index.search_by_threshold(query_embedding, threshold)
            else:
                results = self.faiss_index.search(query_embedding, k)
            
            import json
            memories = []
            for doc, score in results:
                try:
                    memory = json.loads(doc)
                    memory["similarity"] = score
                    memories.append(memory)
                except json.JSONDecodeError:
                    logger.warning(f"Failed to parse memory document: {doc[:50]}...")
            
            return memories
        except Exception as e:
            logger.error(f"Failed to retrieve memories: {str(e)}")
            return []
    
    def should_load_memory(self, query: str) -> bool:
        try:
            query_embedding = self.encode_text(query)
            results = self.faiss_index.search(query_embedding, k=1)
            
            if results:
                similarity = results[0][1]
                return similarity >= settings.memory.load_threshold
            
            return False
        except Exception as e:
            logger.error(f"Failed to check if memory should be loaded: {str(e)}")
            return False
    
    def get_conversation_history(self, session_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        try:
            from app.core.database import get_db_context
            from app.models import Conversation
            
            async with get_db_context() as db:
                conversations = db.query(Conversation).filter(
                    Conversation.session_id == session_id
                ).order_by(Conversation.created_at.desc()).limit(limit).all()
                
                history = []
                for conv in conversations:
                    history.append({
                        "role": conv.role,
                        "content": conv.content,
                        "intent": conv.intent,
                        "timestamp": conv.created_at.isoformat()
                    })
                
                return list(reversed(history))
        except Exception as e:
            logger.error(f"Failed to get conversation history: {str(e)}")
            return []
    
    def clear_session_memory(self, session_id: str) -> bool:
        try:
            from app.core.database import get_db_context
            from app.models import Conversation
            
            async with get_db_context() as db:
                db.query(Conversation).filter(
                    Conversation.session_id == session_id
                ).delete()
            
            logger.info(f"Cleared memory for session: {session_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to clear session memory: {str(e)}")
            return False
    
    def get_memory_stats(self) -> Dict[str, Any]:
        return {
            "total_memories": self.faiss_index.get_document_count(),
            "embedding_model": settings.memory.embedding_model,
            "dimension": settings.faiss.dimension
        }


_memory_manager: Optional[MemoryManager] = None


def get_memory_manager() -> MemoryManager:
    global _memory_manager
    if _memory_manager is None:
        _memory_manager = MemoryManager()
    return _memory_manager
