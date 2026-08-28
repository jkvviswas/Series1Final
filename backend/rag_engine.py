import chromadb
import uuid
from typing import List, Dict, Any

class RAGEngine:
    def __init__(self):
        self.client = None
        self.collection = None

    def _init_db(self):
        if self.client is None:
            self.client = chromadb.Client()
            self.collection = self.client.get_or_create_collection(name="ai_researcher_docs")

    def add_document(self, text: str, metadata: dict = None) -> str:
        self._init_db()
        doc_id = str(uuid.uuid4())
        self.collection.add(
            documents=[text],
            metadatas=[metadata or {"source": "manual_upload"}],
            ids=[doc_id]
        )
        return doc_id

    def query(self, user_question: str, top_k: int = 1) -> str:
        self._init_db()
        results = self.collection.query(
            query_texts=[user_question],
            n_results=top_k
        )
        
        if not results['documents'] or not results['documents'][0]:
            return ""
            
        return results['documents'][0][0]

engine = RAGEngine()
