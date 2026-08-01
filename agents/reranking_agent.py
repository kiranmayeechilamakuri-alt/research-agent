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

            "PubMed": 15,

            "Europe PMC": 14,

            "Semantic Scholar": 12,

            "OpenAlex": 10,

            "CORE": 8,

            "Crossref": 6,

            "arXiv": 6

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
            for w in re.findall(r"\w+", query)
            if len(w) > 2
        }

        title = (paper.title or "").lower()
        abstract = (paper.abstract or "").lower()

        ####################################################
        # Exact title match (highest importance)
        ####################################################

        title_matches = sum(
            1 for w in query_words
            if w in title
        )

        score += title_matches * 40

        ####################################################
        # Abstract match
        ####################################################

        abstract_matches = sum(
            1 for w in query_words
            if w in abstract
        )

        score += abstract_matches * 15

        ####################################################
        # Phrase match bonus
        ####################################################

        if query.lower() in title:
            score += 50

        elif query.lower() in abstract:
            score += 30

        ####################################################
        # Citation Count
        ####################################################

        citations = getattr(
            paper,
            "citation_count",
            0
        )

        score += min(citations, 200) * 0.05

        ####################################################
        # Publication Year
        ####################################################

        try:

            year = int(str(paper.published)[:4])

            if year >= 2024:
                score += 20

            elif year >= 2022:
                score += 15

            elif year >= 2020:
                score += 10

            elif year >= 2017:
                score += 5

        except:
            pass

        ####################################################
        # Source Quality
        ####################################################

        score += self.source_weights.get(
            paper.source,
            5
        )

        ####################################################
        # Metadata Quality
        ####################################################

        if paper.abstract:
            score += 8

        if paper.doi:
            score += 8

        if paper.authors:
            score += 4

        if paper.journal:
            score += 4

        ####################################################
        # PDF Availability
        ####################################################

        if paper.pdf_url:

            url = paper.pdf_url.lower()

            if url.endswith(".pdf"):
                score += 12

            elif "pmc" in url:
                score += 10

            elif "core.ac.uk" in url:
                score += 10

            elif "arxiv.org/pdf/" in url:
                score += 10

        ####################################################
        # Penalty for Missing Abstract
        ####################################################

        if not paper.abstract:
            score -= 15

        ####################################################
        # Penalty for Missing DOI
        ####################################################

        if not paper.doi:
            score -= 5

        return round(score, 2)