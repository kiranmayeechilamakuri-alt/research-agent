"""
Search Coordinator
------------------
Coordinates multiple literature search providers.

Pipeline

arXiv
Semantic Scholar
PubMed
Europe PMC
OpenAlex
CORE
Crossref

↓

Merge

↓

Deduplicate

↓

AI Re-ranking

↓

Return Ranked Papers
"""

from typing import List

from agents.base import PaperResult

from agents.arxiv_client import ArxivSearchClient
from agents.semantic_client import SemanticScholarClient
from agents.pubmed_client import PubMedClient

from agents.reranking_agent import ReRankingAgent
from agents.openalex_client import OpenAlexClient
from agents.core_client import COREClient
from agents.crossref_client import CrossrefClient
from agents.europepmc_client import EuropePMCClient
from agents.metadata_fusion_agent import MetadataFusionAgent
from agents.domain_detection_agent import DomainDetectionAgent
# from agents.enrichment_agent import EnrichmentAgent

class SearchCoordinator:

    def __init__(self):

        self.providers = [

            ArxivSearchClient(),

            SemanticScholarClient(),

            PubMedClient(),

            OpenAlexClient(),

            COREClient(),

            CrossrefClient(),
            
            EuropePMCClient(),

        ]

        self.reranker = ReRankingAgent()
        self.fusion = MetadataFusionAgent()
        self.domain_detector = DomainDetectionAgent()

    ############################################################

    def search(
        self,
        query: str,
        max_results: int = 10
    ) -> List[PaperResult]:

        papers = []
        
        ####################################################
        # Detect Domain
        ####################################################

        domain = self.domain_detector.detect(query)
        
        
        
        
        ####################################################
        # Domain-specific Provider Order
        ####################################################

        if domain.domain == "Biomedical":

            # self.providers = [

            #     PubMedClient(),

            #     EuropePMCClient(),

            #     SemanticScholarClient(),

            #     OpenAlexClient(),

            #     COREClient(),

            #     CrossrefClient(),

            #     ArxivSearchClient(),

            # ]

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

            # self.providers = [

            #     ArxivSearchClient(),

            #     SemanticScholarClient(),

            #     OpenAlexClient(),

            #     COREClient(),

            #     CrossrefClient(),

            #     PubMedClient(),

            #     EuropePMCClient(),

            # ]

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

            # self.providers = [

            #     SemanticScholarClient(),

            #     OpenAlexClient(),

            #     COREClient(),

            #     ArxivSearchClient(),

            #     CrossrefClient(),

            #     PubMedClient(),

            #     EuropePMCClient(),

            # ]
            
            provider_limits = {

                "Semantic Scholar": 70,
                "OpenAlex": 60,
                "CORE": 50,
                "arXiv": 40,
                "Crossref": 30,
                "PubMed": 10,
                "Europe PMC": 10,

            }
            
            

        # elif domain.domain == "Blockchain":

        #     self.providers = [

        #         SemanticScholarClient(),

        #         ArxivSearchClient(),

        #         OpenAlexClient(),

        #         COREClient(),

        #         CrossrefClient(),

        #         PubMedClient(),

        #         EuropePMCClient(),

        #     ]

        else:

            # # Default order
            # self.providers = [

            #     ArxivSearchClient(),

            #     SemanticScholarClient(),

            #     PubMedClient(),

            #     OpenAlexClient(),

            #     COREClient(),

            #     CrossrefClient(),

            #     EuropePMCClient(),

            # ]
            
            provider_limits = {

                provider.source_name: max_results * 4

                for provider in self.providers

            }

        print()
        print("=" * 70)
        print("Detected Domain")
        print("=" * 70)
        print(f"Domain     : {domain.domain}")
        print(f"Confidence : {domain.confidence}")

        # Ask each provider for more papers than needed.
        # Ranking will select the best ones.
        # per_source = max(10, max_results * 2)
        
        # SEARCH_MULTIPLIER = 4

        # per_source = max(
        #     15,
        #     max_results * SEARCH_MULTIPLIER
        # )

        print()
        print("=" * 70)
        print("Provider Order")
        
        print("=" * 70)

        for provider in self.providers:

            print(
                f"{provider.source_name:<20}"

                f"{provider_limits.get(provider.source_name)}"
            )
        
        print("=" * 70)
        print("Searching Sources")
        print("=" * 70)

        for provider in self.providers:

            try:

                print(f"\nSearching {provider.source_name}...")
                print(f"Provider: {provider.source_name}")

                # results = provider.search(
                #     query,
                #     per_source
                # )

                limit = provider_limits.get(

                    provider.source_name,

                    max_results * 4

                )

                results = provider.search(

                    query,

                    limit

                )
                
                
                
                print(f"Retrieved {len(results)} papers")

                papers.extend(results)

            except Exception as e:

                # print(f"{provider.source_name} failed")

                # print(e)

                print()

                print("=" * 60)

                print(f"{provider.source_name} FAILED")

                print(type(e).__name__)

                print(e)

                print("=" * 60)
                
                continue
                        
        ####################################################
        # Deduplicate
        ####################################################

        papers = self.fusion.fuse(
            papers
        )

        ####################################################
        # Provider Summary
        ####################################################

        print()

        print("=" * 70)
        print("Provider Summary")
        print("=" * 70)

        stats = {}

        for paper in papers:

            stats[paper.source] = (

                stats.get(
                    paper.source,
                    0
                ) + 1

            )

        total = 0

        for source, count in sorted(stats.items()):

            total += count

            print(f"{source:<20} : {count}")

        print("-" * 70)

        print(f"{'TOTAL':<20} : {total}")
        ####################################################
        # Re-Rank
        ####################################################

        print()
        print("=" * 70)
        print("Re-ranking Papers")
        print("=" * 70)

        papers = self.reranker.rank(
            papers,
            query
        )

         

        
        
        ####################################################
        # Top Ranked
        ####################################################

        print()
        print("Top Ranked Papers")
        print()

        for i, paper in enumerate(

            papers[:max_results],

            start=1

        ):

            print(

                f"{i:02d}. "

                f"Score={paper.score:.2f} | "

                f"{paper.source:<18} | "

                f"{paper.published:<10} | "

                f"Citations={paper.citation_count:<5} | "

                f"{paper.title[:80]}"

            )

        return papers[:max_results]

    
        

############################################################

if __name__ == "__main__":

    coordinator = SearchCoordinator()

    papers = coordinator.search(

        "tachycardia",

        max_results=10

    )

    print()

    print("=" * 80)

    print("FINAL RESULTS")

    print("=" * 80)

    for i, paper in enumerate(

        papers,

        start=1

    ):

        print()

        print(f"{i}")

        print("Score      :", paper.score)

        print("Title      :", paper.title)

        print("Source     :", paper.source)

        print("Year       :", paper.published)

        print("Journal    :", paper.journal)

        print("Citations  :", paper.citation_count)

        print("DOI        :", paper.doi)

        print("PDF        :", paper.pdf_url)