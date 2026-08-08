from typing import List
import chromadb
from chromadb.utils import embedding_functions

from config import VECTORDB_DIR
from agents.pdf_parser import Chunk
from utils.logger import logger
from collections import defaultdict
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

    def query(self,query_text: str,n_results: int = 20,max_chunks_per_paper: int = 2):

        ####################################################
        # Retrieve More Candidates
        ####################################################

        collection_size = self.collection.count()

        candidate_results = min(
            collection_size,
            max(n_results * 3, 50)
        )
        
        results = self.collection.query(
            query_texts=[query_text],
            n_results=candidate_results,
        )

        ####################################################
        # Convert to Hit Objects
        ####################################################

        all_hits = []

        for doc, meta, dist in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0],
        ):

            all_hits.append(
                {
                    "text": doc,
                    "metadata": meta,
                    "distance": dist,
                }
            )

        ####################################################
        # Diversity Filtering
        ####################################################

        paper_counter = defaultdict(int)

        filtered_hits = []

        for hit in all_hits:

            title = hit["metadata"].get("paper_title", "Unknown")

            if paper_counter[title] >= max_chunks_per_paper:
                continue

            filtered_hits.append(hit)

            paper_counter[title] += 1

            if len(filtered_hits) >= n_results:
                break

        ####################################################
        # Logging
        ####################################################

        logger.info("=" * 60)
        logger.info("Vector Search")
        logger.info("=" * 60)
        logger.info(f"Query                  : {query_text}")
        logger.info(f"Candidate Chunks       : {len(all_hits)}")
        logger.info(f"Returned Chunks        : {len(filtered_hits)}")
        logger.info(f"Unique Papers          : {len(paper_counter)}")
        logger.info("Paper Distribution")

        for title, count in paper_counter.items():

            logger.info(f"  {count:2d}  {title[:70]}")
        
        logger.info(f"Chunks Per Paper Limit : {max_chunks_per_paper}")
        logger.info("=" * 60)

        return filtered_hits
        
        
    def count(self):

        return self.collection.count()