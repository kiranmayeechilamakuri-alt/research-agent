"""
Re-ranking Agent
----------------
Ranks retrieved papers based on multiple signals.

Current scoring:

1. Query match
2. Citation count
3. Publication year
4. Source quality
5. PDF availability & quality

Future upgrades:
- SentenceTransformers CrossEncoder
- BGE Reranker
- Cohere Rerank API
- LLM-based ranking
"""

from typing import List
import re

from agents.base import PaperResult


class ReRankingAgent:

    def __init__(self):

        # Reliability of search providers
        self.source_weights = {

            "Semantic Scholar": 10,

            "PubMed": 9,

            "OpenAlex": 8,

            "CORE": 8,

            "Europe PMC": 8,

            "Crossref": 6,

            "arXiv": 7

        }

    ############################################################

    def rank(
        self,
        papers: List[PaperResult],
        query: str
    ) -> List[PaperResult]:

        for paper in papers:

            paper.score = self.compute_score(
                paper,
                query
            )

        papers.sort(
            key=lambda p: p.score,
            reverse=True
        )

        return papers

    ############################################################

    def compute_score(
        self,
        paper: PaperResult,
        query: str
    ) -> float:

        score = 0.0

        ####################################################
        # Query Match
        ####################################################

        query_words = {

            w.lower()

            for w in re.findall(
                r"\w+",
                query
            )

        }

        text = (

            paper.title +

            " " +

            (paper.abstract or "")

        ).lower()

        matches = sum(

            1

            for w in query_words

            if w in text

        )

        score += matches * 25

        ####################################################
        # Citation Count
        ####################################################

        citations = min(

            getattr(
                paper,
                "citation_count",
                0
            ),

            500

        )

        score += citations * 0.20

        ####################################################
        # Publication Year
        ####################################################

        try:

            year = int(

                str(
                    paper.published
                )[:4]

            )

            score += (year - 2015) * 3

        except Exception:

            pass

        ####################################################
        # Source Reliability
        ####################################################

        score += self.source_weights.get(
            paper.source,
            3
        )

        ####################################################
        # PDF Quality
        ####################################################

        if paper.pdf_url:

            url = paper.pdf_url.lower()

            # Excellent downloadable PDFs
            if (
                url.endswith(".pdf")
                or "article-pdf" in url
                or "downloads." in url
                or "arxiv.org/pdf/" in url
            ):

                score += 50

            # PubMed Central
            elif "pmc" in url:

                score += 45

            # Good repositories
            elif any(repo in url for repo in [

                "core.ac.uk",

                "europepmc",

                "ncbi.nlm.nih.gov",

                "pubmedcentral"

            ]):

                score += 40

            # DOI landing pages
            elif "doi.org" in url:

                score -= 20

            # Frequently blocked publisher URLs
            elif any(domain in url for domain in [

                "wiley.com",

                "lww.com",

                "nejm.org"
                
                "springer.com",

                "nature.com",

                "sciencedirect.com",

                "elsevier.com",

                "tandfonline.com",

                "academic.oup.com",

                "ieeexplore.ieee.org",

                "link.springer.com"

            ]):

                score -= 25

            else:

                score += 10

        ####################################################
        # Small bonus for open repositories
        ####################################################

        if any(

            repo in (paper.pdf_url or "").lower()

            for repo in [

                "hindawi",

                "aacrjournals",

                # "academic.oup",

                "arxiv",

                "pmc",

                "core.ac.uk"
                
                "ncbi.nlm.nih.gov"

            ]

        ):

            score += 15

        ####################################################
        # Final Score
        ####################################################

        return round(score, 2)