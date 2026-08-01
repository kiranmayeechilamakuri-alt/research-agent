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

    print()

    print("=" * 80)

    print("Retrieved Papers")

    print("=" * 80)

    for p in papers:

        print()

        print("Title :", p.title)

        print("Year :", p.published)

        print("Source :", p.source)

        print("Journal :", p.journal)

        print("Citations :", p.citation_count)