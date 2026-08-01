"""
CORE Search Client
------------------
Searches the CORE API for open-access research papers.
"""
from config import CORE_API_KEY
import requests

from agents.base import (
    BaseSearchClient,
    PaperResult
)


class COREClient(BaseSearchClient):

    source_name = "CORE"

    BASE_URL = "https://api.core.ac.uk/v3/search/works"

    def search(
        self,
        query: str,
        max_results: int = 10
    ):

        params = {
            "q": query,
            "limit": max_results
        }
        
        headers = {}

        if CORE_API_KEY:
            headers["Authorization"] = f"Bearer {CORE_API_KEY}"

        response = requests.get(
            self.BASE_URL,
            params=params,
            headers=headers,
            timeout=30
        )

        response.raise_for_status()

        data = response.json()

        papers = []

        for item in data.get("results", []):

            authors = []

            for author in item.get("authors", []):

                if isinstance(author, dict):

                    authors.append(author.get("name", ""))

                else:

                    authors.append(str(author))

            pdf_url = item.get("downloadUrl", "") or ""

            paper = PaperResult(

                paper_id=str(item.get("id", "")),

                title=item.get("title", ""),

                authors=authors,

                abstract=item.get("abstract", "") or "",

                published=str(item.get("yearPublished", "")),

                journal=item.get("publisher", ""),

                doi=item.get("doi", ""),

                citation_count=0,

                url=item.get("identifiers", [""])[0]
                if item.get("identifiers")
                else "",

                pdf_url=pdf_url,

                source=self.source_name

            )

            papers.append(paper)

        return papers