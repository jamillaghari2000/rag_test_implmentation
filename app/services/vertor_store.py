from typing import List, Dict
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
import json
import os


class VectorStore:
    """Simple vector store using FAISS for semantic search."""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """Initialize vector store with embedding model."""
        self.encoder = SentenceTransformer(model_name)
        self.dimension = 384  # Dimension for all-MiniLM-L6-v2
        self.index = faiss.IndexFlatL2(self.dimension)
        self.documents: List[Dict] = []
        
    def add_documents(self, texts: List[str], metadata: List[Dict] = None):
        """
        Add documents to the vector store.
        
        Args:
            texts: List of text documents to add
            metadata: Optional metadata for each document
        """
        if not texts:
            return
        
        # Generate embeddings
        embeddings = self.encoder.encode(texts)
        
        # Add to FAISS index
        self.index.add(np.array(embeddings).astype('float32'))
        
        # Store documents with metadata
        for i, text in enumerate(texts):
            doc = {
                "text": text,
                "metadata": metadata[i] if metadata and i < len(metadata) else {}
            }
            self.documents.append(doc)
    
    def search(self, query: str, k: int = 3) -> List[Dict]:
        """
        Search for similar documents.
        
        Args:
            query: Search query
            k: Number of results to return
            
        Returns:
            List of documents with similarity scores
        """
        if len(self.documents) == 0:
            return []
        
        # Encode query
        query_embedding = self.encoder.encode([query])
        
        # Search
        distances, indices = self.index.search(
            np.array(query_embedding).astype('float32'), 
            min(k, len(self.documents))
        )
        
        # Format results
        results = []
        for i, idx in enumerate(indices[0]):
            if idx < len(self.documents):
                results.append({
                    "document": self.documents[idx],
                    "score": float(distances[0][i])
                })
        
        return results
    
    def save(self, path: str):
        """Save vector store to disk."""
        os.makedirs(path, exist_ok=True)
        faiss.write_index(self.index, f"{path}/faiss.index")
        with open(f"{path}/documents.json", "w") as f:
            json.dump(self.documents, f)
    
    def load(self, path: str):
        """Load vector store from disk."""
        if os.path.exists(f"{path}/faiss.index"):
            self.index = faiss.read_index(f"{path}/faiss.index")
        if os.path.exists(f"{path}/documents.json"):
            with open(f"{path}/documents.json", "r") as f:
                self.documents = json.load(f)