"""
Search Agent
------------
Uses the SearchCoordinator to retrieve papers from
multiple literature sources.
"""

from agents.search_coordinator import SearchCoordinator
from agents.base import PaperResult
from config import DEFAULT_MAX_PAPERS

from typing import List
from utils.logger import logger

class SearchAgent:

    def __init__(self, max_results=DEFAULT_MAX_PAPERS):

        self.max_results = max_results

        self.coordinator = SearchCoordinator()

    ###########################################################

    def run(
        self,
        query: str,
        download=True
    ) -> List[PaperResult]:

        papers = self.coordinator.search(

            query=query,

            max_results=self.max_results

        )

        return papers


###########################################################

if __name__ == "__main__":

    agent = SearchAgent(max_results=10)

    papers = agent.run("tachycardia")

    logger.info("")

    logger.info("=" * 80)

    logger.info("Retrieved Papers")

    logger.info("=" * 80)

    for p in papers:

        logger.info("")

        logger.info("Title :", p.title)

        logger.info("Year :", p.published)

        logger.info("Source :", p.source)

        logger.info("Journal :", p.journal)

        logger.info("Citations :", p.citation_count)