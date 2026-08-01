"""
Search Coordinator
------------------
Coordinates multiple literature search providers.

Pipeline

Query
 ↓
Domain Detection
 ↓
Provider Search
 ↓
Metadata Fusion
 ↓
AI Re-ranking
 ↓
Return ALL Ranked Papers
"""

import time
from collections import defaultdict
from typing import List

from agents.base import PaperResult

from agents.arxiv_client import ArxivSearchClient
from agents.semantic_client import SemanticScholarClient
from agents.pubmed_client import PubMedClient
from agents.openalex_client import OpenAlexClient
from agents.core_client import COREClient
from agents.crossref_client import CrossrefClient
from agents.europepmc_client import EuropePMCClient

from agents.reranking_agent import ReRankingAgent
from agents.metadata_fusion_agent import MetadataFusionAgent
from agents.domain_detection_agent import DomainDetectionAgent

from utils.logger import logger


class SearchCoordinator:

    def __init__(self):

        ####################################################
        # Search Providers
        ####################################################

        self.providers = [

            ArxivSearchClient(),

            SemanticScholarClient(),

            PubMedClient(),

            OpenAlexClient(),

            COREClient(),

            CrossrefClient(),

            EuropePMCClient(),

        ]

        ####################################################
        # Processing Agents
        ####################################################

        self.reranker = ReRankingAgent()

        self.fusion = MetadataFusionAgent()

        self.domain_detector = DomainDetectionAgent()

    ############################################################
    # Helper Functions
    ############################################################

    def _divider(self, title):

        logger.info("")
        logger.info("=" * 70)
        logger.info(title)
        logger.info("=" * 70)

    def _provider_summary(self, stats):

        self._divider("Provider Summary")

        total = 0

        for source, count in sorted(stats.items()):

            total += count

            logger.info(f"{source:<20} : {count}")

        logger.info("-" * 70)

        logger.info(f"{'TOTAL':<20} : {total}")

    def _search_summary(
        self,
        query,
        retrieved,
        unique,
        elapsed
    ):

        self._divider("SEARCH SUMMARY")

        logger.info(f"Query              : {query}")
        logger.info(f"Providers Used     : {len(self.providers)}")
        logger.info(f"Papers Retrieved   : {retrieved}")
        logger.info(f"Unique Papers      : {unique}")
        logger.info(f"Search Time        : {elapsed:.2f} sec")

        logger.info("=" * 70)

    ############################################################

    def search(
        self,
        query: str,
        max_results: int = 10
    ) -> List[PaperResult]:

        pipeline_start = time.time()

        papers = []

        provider_stats = defaultdict(int)
        ####################################################
        # Search Query
        ####################################################

        self._divider("SEARCH QUERY")

        logger.info(query)

        ####################################################
        # Detect Domain
        ####################################################

        self._divider("DOMAIN DETECTION")

        detect_start = time.time()

        domain = self.domain_detector.detect(query)

        detect_time = time.time() - detect_start

        logger.info(f"Domain      : {domain.domain}")
        logger.info(f"Confidence  : {domain.confidence:.2f}")
        logger.info(f"Time        : {detect_time:.2f} sec")

        ####################################################
        # Provider Allocation
        ####################################################

        DEFAULT_LIMIT = max(max_results * 4, 30)

        if domain.confidence < 0.50:

            logger.warning(
                "Low confidence domain detection."
            )

            logger.warning(
                "Using balanced provider allocation."
            )

            provider_limits = {

                provider.source_name: DEFAULT_LIMIT

                for provider in self.providers

            }

        elif domain.domain == "Biomedical":

            provider_limits = {

                "PubMed": 80,
                "Europe PMC": 70,
                "Semantic Scholar": 60,
                "OpenAlex": 50,
                "CORE": 40,
                "Crossref": 30,
                "arXiv": 20,

            }

        elif domain.domain == "Computer Vision":

            provider_limits = {

                "arXiv": 80,
                "Semantic Scholar": 70,
                "OpenAlex": 60,
                "CORE": 50,
                "Crossref": 30,
                "PubMed": 15,
                "Europe PMC": 10,

            }

        elif domain.domain == "IoT":

            provider_limits = {

                "Semantic Scholar": 70,
                "OpenAlex": 60,
                "CORE": 50,
                "arXiv": 40,
                "Crossref": 30,
                "PubMed": 10,
                "Europe PMC": 10,

            }

        else:

            provider_limits = {

                provider.source_name: DEFAULT_LIMIT

                for provider in self.providers

            }

        ####################################################
        # Provider Allocation Table
        ####################################################

        self._divider("PROVIDER ALLOCATION")

        for provider in self.providers:

            logger.info(

                f"{provider.source_name:<20}"

                f"{provider_limits.get(provider.source_name)}"

            )

        ####################################################
        # Search Providers
        ####################################################

        self._divider("SEARCHING SOURCES")

        total_providers = len(self.providers)

        for index, provider in enumerate(

            self.providers,

            start=1

        ):

            limit = provider_limits.get(

                provider.source_name,

                DEFAULT_LIMIT

            )

            logger.info("")
            logger.info("-" * 60)
            logger.info(

                f"[{index}/{total_providers}] "

                f"{provider.source_name}"

            )

            logger.info(f"Requested : {limit}")

            provider_start = time.time()

            try:

                results = provider.search(

                    query,

                    limit

                )

                elapsed = time.time() - provider_start

                papers.extend(results)

                provider_stats[provider.source_name] = len(results)

                logger.info(

                    f"Retrieved : {len(results)}"

                )

                logger.info(

                    f"Elapsed   : {elapsed:.2f} sec"

                )

            except Exception:

                logger.exception(

                    f"{provider.source_name} FAILED"

                )

                continue

        ####################################################
        # Retrieval Summary
        ####################################################

        self._divider("RETRIEVAL SUMMARY")

        total_retrieved = sum(

            provider_stats.values()

        )

        for provider, count in sorted(

            provider_stats.items()

        ):

            logger.info(

                f"{provider:<20}: {count}"

            )

        logger.info("-" * 70)

        logger.info(

            f"{'TOTAL RETRIEVED':<20}: {total_retrieved}"

        )
        ####################################################
        # Metadata Fusion
        ####################################################

        self._divider("METADATA FUSION")

        retrieved_before_fusion = len(papers)

        fusion_start = time.time()

        papers = self.fusion.fuse(papers)

        fusion_time = time.time() - fusion_start

        duplicates_removed = retrieved_before_fusion - len(papers)

        logger.info(f"Retrieved Papers   : {retrieved_before_fusion}")
        logger.info(f"Unique Papers      : {len(papers)}")
        logger.info(f"Duplicates Removed : {duplicates_removed}")
        logger.info(f"Fusion Time        : {fusion_time:.2f} sec")

        ####################################################
        # Provider Summary
        ####################################################

        stats = defaultdict(int)

        for paper in papers:

            stats[paper.source] += 1

        self._provider_summary(stats)

        ####################################################
        # AI Re-ranking
        ####################################################

        self._divider("AI RE-RANKING")

        ranking_start = time.time()

        papers = self.reranker.rank(

            papers,

            query

        )

        ranking_time = time.time() - ranking_start

        logger.info(f"Ranking Time : {ranking_time:.2f} sec")

        ####################################################
        # Dataset Statistics
        ####################################################

        self._divider("DATASET STATISTICS")

        citation_sum = 0

        citation_count = 0

        years = []

        metadata_scores = []

        for paper in papers:

            ################################################
            # Citations
            ################################################

            if paper.citation_count:

                citation_sum += paper.citation_count

                citation_count += 1

            ################################################
            # Year
            ################################################

            try:

                years.append(

                    int(str(paper.published)[:4])

                )

            except:

                pass

            ################################################
            # Metadata Score
            ################################################

            if hasattr(

                paper,

                "metadata_score"

            ):

                metadata_scores.append(

                    paper.metadata_score

                )

        if citation_count:

            logger.info(

                f"Average Citations : {citation_sum/citation_count:.2f}"

            )

        if years:

            logger.info(

                f"Average Year      : {sum(years)/len(years):.1f}"

            )

            logger.info(

                f"Newest Paper      : {max(years)}"

            )

            logger.info(

                f"Oldest Paper      : {min(years)}"

            )

        if metadata_scores:

            logger.info(

                f"Average Metadata  : "

                f"{sum(metadata_scores)/len(metadata_scores):.2f}/5"

            )

        ####################################################
        # Top Ranked Papers
        ####################################################

        self._divider("TOP RANKED PAPERS")

        for i, paper in enumerate(

            papers[:max_results],

            start=1

        ):

            logger.info(

                f"{i:02d}. "

                f"Score={paper.score:.2f} | "

                f"{paper.source:<18} | "

                f"{paper.published:<10} | "

                f"Citations={paper.citation_count:<5} | "

                f"{paper.title[:80]}"

            )

        ####################################################
        # Search Summary
        ####################################################

        pipeline_time = time.time() - pipeline_start

        self._search_summary(

            query=query,

            retrieved=retrieved_before_fusion,

            unique=len(papers),

            elapsed=pipeline_time

        )
        ####################################################
        # Return ALL Ranked Papers
        ####################################################

        self._divider("RETURNING RANKED PAPERS")

        logger.info(

            f"Total Ranked Papers : {len(papers)}"

        )

        logger.info(

            f"Requested Top Papers: {max_results}"

        )

        logger.info(

            "Returning COMPLETE ranked list to downstream pipeline."

        )

        ####################################################
        # End Search Timer
        ####################################################

        total_time = time.time() - pipeline_start

        logger.info("")
        logger.info("=" * 70)
        logger.info("SEARCH PIPELINE COMPLETED")
        logger.info("=" * 70)
        logger.info(f"Total Pipeline Time : {total_time:.2f} sec")
        logger.info("=" * 70)

        return papers


############################################################
# Test
############################################################

if __name__ == "__main__":

    coordinator = SearchCoordinator()

    TEST_QUERY = "tachycardia"

    logger.info("")
    logger.info("=" * 80)
    logger.info("SEARCH COORDINATOR TEST")
    logger.info("=" * 80)
    logger.info(f"Query : {TEST_QUERY}")
    logger.info("=" * 80)

    papers = coordinator.search(

        TEST_QUERY,

        max_results=10

    )

    logger.info("")
    logger.info("=" * 80)
    logger.info("FINAL RESULTS")
    logger.info("=" * 80)

    for i, paper in enumerate(

        papers[:10],

        start=1

    ):

        logger.info("")

        logger.info(f"Rank        : {i}")
        logger.info(f"Score       : {paper.score:.2f}")
        logger.info(f"Title       : {paper.title}")
        logger.info(f"Source      : {paper.source}")
        logger.info(f"Year        : {paper.published}")
        logger.info(f"Journal     : {paper.journal}")
        logger.info(f"Citations   : {paper.citation_count}")
        logger.info(f"DOI         : {paper.doi}")
        logger.info(f"PDF         : {paper.pdf_url}")

    logger.info("")
    logger.info("=" * 80)
    logger.info(f"Returned {len(papers)} ranked papers.")
    logger.info("=" * 80)