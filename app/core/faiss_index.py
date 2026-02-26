import faiss
import numpy as np
from typing import List, Tuple, Optional
from pathlib import Path
from loguru import logger

from config import settings


class FAISSIndex:
    def __init__(self):
        self.index = None
        self.documents = []
        self.embeddings = None
        self.dimension = settings.faiss.dimension
        self.index_path = Path(settings.faiss.index_path)
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
    
    def init_index(self):
        if self.index_path.exists():
            self.load_index()
        else:
            self.create_index()
    
    def create_index(self):
        index_type = settings.faiss.index_type
        
        if index_type == "IndexFlatIP":
            self.index = faiss.IndexFlatIP(self.dimension)
        elif index_type == "IndexFlatL2":
            self.index = faiss.IndexFlatL2(self.dimension)
        elif index_type == "IndexIVFFlat":
            quantizer = faiss.IndexFlatIP(self.dimension)
            self.index = faiss.IndexIVFFlat(quantizer, self.dimension, 100)
        else:
            self.index = faiss.IndexFlatIP(self.dimension)
        
        logger.info(f"Created new FAISS index: {index_type}")
    
    def load_index(self):
        try:
            self.index = faiss.read_index(str(self.index_path))
            logger.info(f"Loaded FAISS index from {self.index_path}")
        except Exception as e:
            logger.error(f"Failed to load FAISS index: {str(e)}")
            self.create_index()
    
    def save_index(self):
        try:
            faiss.write_index(self.index, str(self.index_path))
            logger.info(f"Saved FAISS index to {self.index_path}")
        except Exception as e:
            logger.error(f"Failed to save FAISS index: {str(e)}")
    
    def add_documents(self, embeddings: np.ndarray, documents: List[str]):
        if self.index is None:
            self.init_index()
        
        if isinstance(embeddings, list):
            embeddings = np.array(embeddings, dtype=np.float32)
        
        embeddings = embeddings / np.linalg.norm(embeddings, axis=1, keepdims=True)
        
        self.index.add(embeddings)
        self.documents.extend(documents)
        
        if self.embeddings is None:
            self.embeddings = embeddings
        else:
            self.embeddings = np.vstack([self.embeddings, embeddings])
        
        self.save_index()
        logger.info(f"Added {len(documents)} documents to FAISS index")
    
    def search(self, query_embedding: np.ndarray, k: int = 5) -> List[Tuple[str, float]]:
        if self.index is None or self.index.ntotal == 0:
            return []
        
        if isinstance(query_embedding, list):
            query_embedding = np.array(query_embedding, dtype=np.float32)
        
        query_embedding = query_embedding / np.linalg.norm(query_embedding)
        query_embedding = query_embedding.reshape(1, -1)
        
        k = min(k, self.index.ntotal)
        distances, indices = self.index.search(query_embedding, k)
        
        results = []
        for idx, dist in zip(indices[0], distances[0]):
            if idx < len(self.documents):
                results.append((self.documents[idx], float(dist)))
        
        return results
    
    def search_by_threshold(self, query_embedding: np.ndarray, threshold: float = 0.8) -> List[Tuple[str, float]]:
        results = self.search(query_embedding, k=20)
        return [(doc, score) for doc, score in results if score >= threshold]
    
    def remove_document(self, index: int):
        if index < len(self.documents):
            self.documents.pop(index)
            if self.embeddings is not None and index < len(self.embeddings):
                self.embeddings = np.delete(self.embeddings, index, axis=0)
            logger.info(f"Removed document at index {index}")
    
    def clear(self):
        self.index = None
        self.documents = []
        self.embeddings = None
        self.create_index()
        logger.info("Cleared FAISS index")
    
    def get_document_count(self) -> int:
        return len(self.documents)


_faiss_index: Optional[FAISSIndex] = None


def init_faiss():
    global _faiss_index
    if _faiss_index is None:
        _faiss_index = FAISSIndex()
        _faiss_index.init_index()
    return _faiss_index


def get_faiss_index() -> FAISSIndex:
    if _faiss_index is None:
        return init_faiss()
    return _faiss_index
