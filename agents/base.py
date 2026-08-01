"""
Base classes for all literature search providers.

Every search source (arXiv, PubMed, Semantic Scholar,
OpenAlex, CORE, Crossref, IEEE...) should return
PaperResult objects defined here.

This keeps the rest of the pipeline completely independent
of the search provider.
"""

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class PaperResult:
    """
    Common paper representation used throughout the project.
    """

    # -------------------------
    # Basic Metadata
    # -------------------------

    paper_id: str

    title: str

    authors: List[str]

    abstract: str

    published: str

    # -------------------------
    # Publication Metadata
    # -------------------------

    journal: str = ""

    conference: str = ""

    publisher: str = ""

    volume: str = ""

    issue: str = ""

    pages: str = ""

    doi: str = ""

    citation_count: int = 0

    # -------------------------
    # Open-access identifiers
    # -------------------------

    # NEW: enables the PMC full-text fallback in PDFDownloadAgent
    pmcid: str = ""

    # -------------------------
    # URLs
    # -------------------------

    url: str = ""

    pdf_url: str = ""

    local_pdf_path: str = ""

    # -------------------------
    # Source
    # -------------------------

    source: str = ""

    # -------------------------
    # Keywords
    # -------------------------

    keywords: List[str] = field(default_factory=list)

    # -------------------------
    # Ranking Score
    # -------------------------

    score: float = 0.0


class BaseSearchClient:
    """
    Every search provider inherits from this.
    """

    source_name = "Unknown"

    def search(self, query: str, max_results: int):

        raise NotImplementedError(
            "Search client must implement search()."
        )
