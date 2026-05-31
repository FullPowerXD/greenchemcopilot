import os
import chromadb
from chromadb.config import Settings as ChromaSettings
from typing import List, Dict
from app.config import settings


class RAGEngine:
    def __init__(self):
        self.client = chromadb.PersistentClient(
            path=settings.chromadb_dir,
            settings=ChromaSettings(anonymized_telemetry=False)
        )
        self.collection = self.client.get_or_create_collection(
            name="greenchen_knowledge",
            metadata={"hnsw:space": "cosine"}
        )

    def add_document_chunks(self, doc_id: int, chunks: List[str]):
        if not chunks:
            return
        ids = [f"doc_{doc_id}_chunk_{i}" for i in range(len(chunks))]
        metadatas = [{"doc_id": doc_id, "chunk_index": i} for i in range(len(chunks))]

        self.collection.add(
            documents=chunks,
            ids=ids,
            metadatas=metadatas,
        )

    def query(self, query_text: str, n_results: int = 5) -> List[Dict]:
        results = self.collection.query(
            query_texts=[query_text],
            n_results=n_results,
        )
        retrieved = []
        if results and results["documents"]:
            for i, doc in enumerate(results["documents"][0]):
                retrieved.append({
                    "content": doc,
                    "score": results["distances"][0][i] if results["distances"] else 0,
                    "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                })
        return retrieved

    def delete_document(self, doc_id: int):
        where_filter = {"doc_id": doc_id}
        existing = self.collection.get(where=where_filter)
        if existing and existing["ids"]:
            self.collection.delete(ids=existing["ids"])

    def get_stats(self) -> Dict:
        count = self.collection.count()
        return {"total_chunks": count}


rag_engine = RAGEngine()
