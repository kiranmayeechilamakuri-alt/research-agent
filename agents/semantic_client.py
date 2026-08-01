"""
Semantic Scholar Search Client
------------------------------
Searches Semantic Scholar Graph API.
"""

import requests
from config import SEMANTIC_API_KEY

from agents.base import (
    BaseSearchClient,
    PaperResult
)


class SemanticScholarClient(BaseSearchClient):

    source_name = "Semantic Scholar"

    BASE_URL = (
        "https://api.semanticscholar.org/graph/v1/paper/search"
    )

    def search(
        self,
        query: str,
        max_results: int = 5
    ):

        params = {

            "query": query,

            "limit": max_results,

            "fields": ",".join([
                "paperId",
                "title",
                "authors",
                "abstract",
                "year",
                "venue",
                "publicationVenue",
                "externalIds",
                "url",
                "citationCount",
                "openAccessPdf"
            ])
        }

        # -------------------------
        # Headers
        # -------------------------

        headers = {}

        if SEMANTIC_API_KEY:

            headers["x-api-key"] = SEMANTIC_API_KEY

        # -------------------------
        # Request
        # -------------------------

        response = requests.get(

            self.BASE_URL,

            params=params,

            headers=headers,

            timeout=30

        )

        response.raise_for_status()

        data = response.json()

        papers = []

        for item in data.get("data", []):

            doi = ""

            external = item.get(
                "externalIds",
                {}
            )

            if external:

                doi = external.get(
                    "DOI",
                    ""
                )

            pdf_url = ""

            oa = item.get(
                "openAccessPdf"
            )

            if oa:

                pdf_url = oa.get(
                    "url",
                    ""
                )

            authors = [

                a["name"]

                for a in item.get(
                    "authors",
                    []
                )

            ]

            paper = PaperResult(

                paper_id=item.get(
                    "paperId",
                    ""
                ),

                title=item.get(
                    "title",
                    ""
                ),

                authors=authors,

                abstract=item.get(
                    "abstract",
                    ""
                ) or "",

                published=str(
                    item.get(
                        "year",
                        ""
                    )
                ),

                journal=item.get(
                    "venue",
                    ""
                ),

                doi=doi,

                citation_count=item.get(
                    "citationCount",
                    0
                ),

                url=item.get(
                    "url",
                    ""
                ),

                pdf_url=pdf_url,

                source=self.source_name

            )

            papers.append(
                paper
            )

        return papers