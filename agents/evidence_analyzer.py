"""
Evidence Analyzer
-----------------

Analyzes the retrieved evidence before allowing
the LLM to generate an answer.

This module computes

• Confidence Score
• Confidence Level
• Average Similarity
• Maximum Similarity
• Retrieved Chunks
• Unique Papers
• Evidence Quality
• Allow / Reject decision
"""

from dataclasses import dataclass
from typing import List
from utils.logger import logger

# ==========================================================
# Result Object
# ==========================================================

@dataclass
class EvidenceResult:

    allow_answer: bool

    confidence_score: float

    confidence_level: str

    reason: str

    retrieved_chunks: int

    unique_papers: int

    average_similarity: float

    maximum_similarity: float


# ==========================================================
# Evidence Analyzer
# ==========================================================

class EvidenceAnalyzer:

    def __init__(self):

        self.high_threshold = 80

        self.medium_threshold = 60

    #########################################################

    def analyze(self, hits: List[dict]) -> EvidenceResult:

        if len(hits) == 0:

            return EvidenceResult(

                allow_answer=False,

                confidence_score=0,

                confidence_level="Low",

                reason="No relevant literature retrieved.",

                retrieved_chunks=0,

                unique_papers=0,

                average_similarity=0,

                maximum_similarity=0

            )

        # --------------------------------------------------
        # Distances → Similarities
        # --------------------------------------------------

        similarities = []

        paper_ids = []

        for hit in hits:

            distance = hit.get("distance", 1)

            # Chroma default cosine distance

            if distance <= 1:

                similarity = 1 - distance

            else:

                similarity = 1 / (1 + distance)

            similarity = max(0, min(similarity, 1))

            similarities.append(similarity)

            paper_ids.append(

                hit["metadata"]["paper_id"]

            )

        # --------------------------------------------------

        retrieved_chunks = len(hits)

        unique_papers = len(set(paper_ids))

        avg_similarity = sum(similarities) / len(similarities)

        max_similarity = max(similarities)

        # --------------------------------------------------
        # Score Components
        # --------------------------------------------------

        similarity_score = avg_similarity * 45

        chunk_score = min(

            retrieved_chunks / 10,

            1

        ) * 20

        paper_score = min(

            unique_papers / 5,

            1

        ) * 20

        consistency = 1 - (

            max_similarity - avg_similarity

        )

        consistency = max(

            0,

            min(consistency, 1)

        )

        consistency_score = consistency * 15

        confidence = round(

            similarity_score +

            chunk_score +

            paper_score +

            consistency_score,

            2

        )

        # --------------------------------------------------
        # Confidence Level
        # --------------------------------------------------

        if confidence >= self.high_threshold:

            level = "High"

            allow = True

            reason = "Strong supporting evidence retrieved."

        elif confidence >= self.medium_threshold:

            level = "Medium"

            allow = True

            reason = (

                "Moderate supporting evidence retrieved."

            )

        else:

            level = "Low"

            allow = False

            reason = (

                "Insufficient supporting evidence."

            )

        return EvidenceResult(

            allow_answer=allow,

            confidence_score=confidence,

            confidence_level=level,

            reason=reason,

            retrieved_chunks=retrieved_chunks,

            unique_papers=unique_papers,

            average_similarity=round(

                avg_similarity,

                3

            ),

            maximum_similarity=round(

                max_similarity,

                3

            )

        )


# ==========================================================
# Local Test
# ==========================================================

if __name__ == "__main__":

    analyzer = EvidenceAnalyzer()

    hits = [

        {

            "distance":0.08,

            "metadata":{"paper_id":"p1"}

        },

        {

            "distance":0.12,

            "metadata":{"paper_id":"p1"}

        },

        {

            "distance":0.14,

            "metadata":{"paper_id":"p2"}

        },

        {

            "distance":0.19,

            "metadata":{"paper_id":"p3"}

        },

        {

            "distance":0.21,

            "metadata":{"paper_id":"p4"}

        }

    ]

    result = analyzer.analyze(hits)

    logger.info("")

    logger.info("="*60)

    logger.info("Evidence Analysis")

    logger.info("="*60)

    logger.info("")

    logger.info(result)