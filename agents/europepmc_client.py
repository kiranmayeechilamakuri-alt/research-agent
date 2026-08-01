"""
Europe PMC Search Client
------------------------
Searches Europe PMC for biomedical literature.
"""

import requests

from agents.base import (
    BaseSearchClient,
    PaperResult
)
from utils.logger import logger

class EuropePMCClient(BaseSearchClient):

    source_name = "Europe PMC"

    BASE_URL = (
        "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
    )

    def search(
        self,
        query: str,
        max_results: int = 10
    ):

        params = {
            "query": query,
            "format": "json",
            "resultType": "core",
            "pageSize": min(max_results, 100)

        }

        response = requests.get(
            self.BASE_URL,
            params=params,
            timeout=30
        )

        response.raise_for_status()
        data = response.json()
        papers = []
        DEBUG = False
        for item in data.get("resultList", {}).get("result", []):
            try:
                ##########################################
                # Authors
                ##########################################

                author_string = item.get(
                    "authorString",
                    ""
                ) or ""

                authors = [
                    a.strip()
                    for a in author_string.split(",")
                    if a.strip()
                ]

                ##########################################
                # IDs
                ##########################################

                doi = item.get(
                    "doi",
                    ""
                ) or ""

                pmcid = item.get(
                    "pmcid",
                    ""
                ) or ""

                ##########################################
                # PDF URL
                ##########################################

                pdf_url = ""

                full_text_urls = (
                    item.get("fullTextUrlList", {})
                    .get("fullTextUrl", [])
                )

                for entry in full_text_urls:
                    if entry.get("documentStyle", "").lower() == "pdf":
                        pdf_url = entry.get("url", "")
                        break

                # Fallback
                is_open = (
                        item.get("isOpenAccess", "N") == "Y"
                )
                if not pdf_url and pmcid and is_open:
                    pdf_url = (
                        # f"https://europepmc.org/articles/{pmcid}?pdf=render"
                        f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/pdf/"
                    )

                ##########################################
                # Debug
                ##########################################

                # if DEBUG:

                logger.info("")

                logger.info(item.get("title", "")[:80])
                logger.info("PMCID :", pmcid)
                logger.info("DOI   :", doi)
                logger.info("PDF   :", pdf_url)

                ##########################################
                # Paper
                ##########################################

                paper = PaperResult(
                    paper_id=item.get(
                        "id",
                        ""
                    ),
                    title=item.get(
                        "title",
                        ""
                    ),
                    authors=authors,
                    abstract=item.get(
                        "abstractText",
                        ""
                    ) or "",
                    published=str(
                        item.get(
                            "pubYear",
                            ""
                        )
                    ),
                    journal=item.get(
                        "journalTitle",
                        ""
                    ),
                    pmcid=pmcid,
                    doi=doi,
                    citation_count=0,
                    url=item.get(
                        "fullTextUrl",
                        f"https://europepmc.org/search?query={item.get('id', '')}"
                    ),
                    pdf_url=pdf_url,
                    source=self.source_name

                )

                papers.append(paper)

            except Exception as e:

                logger.info(
                    "EuropePMC skipped one paper:",
                    e
                )

                continue

        return papers