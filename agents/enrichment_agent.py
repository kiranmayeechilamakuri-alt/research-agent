"""
Enrichment Agent
----------------
Enriches paper metadata before PDF downloading.
"""

from typing import List

from agents.base import PaperResult
from utils.logger import logger

class EnrichmentAgent:

    def enrich(
        self,
        papers: List[PaperResult]
    ) -> List[PaperResult]:

        logger.info("")
        logger.info("=" * 60)
        logger.info("Metadata Enrichment")
        logger.info("=" * 60)

        for paper in papers:

            score = 0

            if paper.abstract:
                score += 1

            if paper.doi:
                score += 1

            if getattr(paper, "pmcid", None):
                score += 1

            if paper.pdf_url:
                score += 1

            if getattr(paper, "citation_count", 0):
                score += 1

            logger.info(
                f"{paper.title[:60]:60}  "
                f"Metadata Score : {score}/5"
            )

        logger.info("=" * 60)

        return papers