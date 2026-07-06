"""
Vector Database layer (ChromaDB)
--------------------------------
Stores embedded chunks and exposes similarity search. Uses a local
sentence-transformers model so this runs without any embedding API key.
"""
from typing import List
import chromadb
from chromadb.utils import embedding_functions

from config import VECTORDB_DIR
from agents.pdf_parser import Chunk


class VectorStore:
    def __init__(self, collection_name: str = "papers"):
        self.client = chromadb.PersistentClient(path=VECTORDB_DIR)
        # Lightweight built-in ONNX embedding model (all-MiniLM-L6-v2 export).
        # Avoids pulling in the full torch/sentence-transformers stack.
        self.embedder = embedding_functions.DefaultEmbeddingFunction()
        self.collection = self.client.get_or_create_collection(
            name=collection_name, embedding_function=self.embedder
        )

    def add_chunks(self, chunks: List[Chunk]):
        if not chunks:
            return
        self.collection.add(
            ids=[c.chunk_id for c in chunks],
            documents=[c.text for c in chunks],
            metadatas=[
                {"paper_id": c.paper_id, "paper_title": c.paper_title, "page": c.page}
                for c in chunks
            ],
        )

    def query(self, query_text: str, n_results: int = 5):
        results = self.collection.query(query_texts=[query_text], n_results=n_results)
        hits = []
        for doc, meta, dist in zip(
            results["documents"][0], results["metadatas"][0], results["distances"][0]
        ):
            hits.append({"text": doc, "metadata": meta, "distance": dist})
        return hits

    def count(self) -> int:
        return self.collection.count()


if __name__ == "__main__":
    store = VectorStore()
    print(f"Chunks currently stored: {store.count()}")
