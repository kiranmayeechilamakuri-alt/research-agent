from typing import List
import chromadb
from chromadb.utils import embedding_functions

from config import VECTORDB_DIR
from agents.pdf_parser import Chunk
from utils.logger import logger

class VectorStore:

    COLLECTION_NAME = "papers"

    def __init__(self):

        self.client = chromadb.PersistentClient(path=VECTORDB_DIR)

        self.embedder = embedding_functions.DefaultEmbeddingFunction()

        self.collection = self.client.get_or_create_collection(
            name=self.COLLECTION_NAME,
            embedding_function=self.embedder
        )

    # -------------------------------------------------------

    def reset_collection(self):
        """Deletes the previous collection before indexing."""

        try:

            self.client.delete_collection(self.COLLECTION_NAME)

            logger.info("Previous Chroma collection deleted.")

        except Exception:

            logger.info("No previous collection found.")

        self.collection = self.client.get_or_create_collection(
            name=self.COLLECTION_NAME,
            embedding_function=self.embedder
        )

    # -------------------------------------------------------

    def add_chunks(self, chunks: List[Chunk]):

        if not chunks:
            return

        self.collection.add(
            ids=[c.chunk_id for c in chunks],
            documents=[c.text for c in chunks],
            metadatas=[
                {
                    "paper_id": c.paper_id,
                    "paper_title": c.paper_title,
                    "authors": c.authors,
                    "published": c.published,
                    "summary": c.summary,
                    "page": c.page,
                }
                for c in chunks
            ],
        )

    # -------------------------------------------------------

    def query(self, query_text: str, n_results: int = 5):

        results = self.collection.query(
            query_texts=[query_text],
            n_results=n_results,
        )

        hits = []

        for doc, meta, dist in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0],
        ):

            hits.append(
                {
                    "text": doc,
                    "metadata": meta,
                    "distance": dist,
                }
            )

        return hits

    # -------------------------------------------------------

    def count(self):

        return self.collection.count()