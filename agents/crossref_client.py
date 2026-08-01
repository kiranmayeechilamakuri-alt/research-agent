"""
Crossref Search Client
----------------------
Searches Crossref metadata API.
"""

import requests
from config import OPENALEX_EMAIL

from agents.base import (
    BaseSearchClient,
    PaperResult
)


class CrossrefClient(BaseSearchClient):

    source_name = "Crossref"

    BASE_URL = "https://api.crossref.org/works"

    def search(
        self,
        query: str,
        max_results: int = 10
    ):

        params = {
            "query": query,
            "rows": max_results
        }

        
        headers = {}

        if OPENALEX_EMAIL:

            headers["User-Agent"] = (
                f"ResearchAssistant ({OPENALEX_EMAIL})"
            )
        
        response = requests.get(
            self.BASE_URL,
            params=params,
            headers=headers,
            timeout=30
        )

        response.raise_for_status()

        data = response.json()

        papers = []

        for item in data.get("message", {}).get("items", []):

            # -------------------------
            # Authors
            # -------------------------

            authors = []

            for a in item.get("author", []):

                given = a.get("given", "")
                family = a.get("family", "")

                authors.append(
                    f"{given} {family}".strip()
                )

            # -------------------------
            # Title
            # -------------------------

            title = ""

            if item.get("title"):

                title = item["title"][0]

            # -------------------------
            # Year
            # -------------------------

            year = ""

            try:

                year = str(
                    item["published-print"]["date-parts"][0][0]
                )

            except Exception:

                try:

                    year = str(
                        item["published-online"]["date-parts"][0][0]
                    )

                except Exception:

                    pass

            # -------------------------
            # Journal
            # -------------------------

            journal = ""

            if item.get("container-title"):

                journal = item["container-title"][0]

            # -------------------------
            # DOI
            # -------------------------

            doi = item.get("DOI", "")

            # -------------------------
            # URL
            # -------------------------

            url = item.get("URL", "")

            paper = PaperResult(

                paper_id=doi.replace("/", "_"),

                title=title,

                authors=authors,

                abstract="",

                published=year,

                journal=journal,

                doi=doi,

                citation_count=item.get(
                    "is-referenced-by-count",
                    0
                ),

                url=url,

                pdf_url="",

                source=self.source_name

            )

            papers.append(paper)

        return papers