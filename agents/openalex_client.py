"""
OpenAlex Search Client
----------------------
Searches OpenAlex for scholarly papers.

Returns PaperResult objects.
"""

import re
from config import OPENALEX_EMAIL
import requests

from agents.base import (
    BaseSearchClient,
    PaperResult
)
from utils.logger import logger


class OpenAlexClient(BaseSearchClient):

    source_name = "OpenAlex"

    BASE_URL = "https://api.openalex.org/works"

    def search(
        self,
        query: str,
        max_results: int = 10
    ):

        params = {
            "search": query,
            "per-page": min(max_results, 100)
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

        DEBUG = False

        for item in data.get("results", []):

            try:

                ##########################################
                # Authors
                ##########################################

                authors = []

                for author in item.get("authorships", []):

                    author_info = author.get("author") or {}

                    name = author_info.get("display_name")

                    if name:
                        authors.append(name)

                ##########################################
                # Journal
                ##########################################

                primary_location = item.get("primary_location") or {}

                source = primary_location.get("source") or {}

                journal = source.get(
                    "display_name",
                    ""
                )

                ##########################################
                # PDF URL
                ##########################################

                pdf_url = ""

                # Best OA Location
                best_location = item.get(
                    "best_oa_location"
                ) or {}

                pdf_url = best_location.get(
                    "pdf_url",
                    ""
                ) or ""

                # Other locations
                if not pdf_url:

                    for loc in item.get(
                        "locations",
                        []
                    ):

                        if not loc:
                            continue

                        pdf = loc.get(
                            "pdf_url"
                        )

                        if pdf:
                            pdf_url = pdf
                            break

                # Open Access fallback
                if not pdf_url:

                    oa = item.get(
                        "open_access"
                    ) or {}

                    pdf_url = oa.get(
                        "oa_url",
                        ""
                    ) or ""

                ##########################################
                # PMCID
                # ------------------------------------------------
                # NEW: OpenAlex's own oa_url often resolves to a bare
                # PMC landing page (e.g. .../pmc/articles/4130348,
                # missing the "PMC" prefix and "/pdf/" suffix) which
                # returns HTML, not a PDF. Extracting the real PMCID
                # here lets PDFDownloadAgent's fallback chain reach a
                # working Europe PMC render URL when pdf_url fails.
                ##########################################

                pmcid = ""

                ids = item.get("ids") or {}
                raw_pmcid = ids.get("pmcid", "")

                if raw_pmcid:
                    # raw_pmcid is typically a full URL like
                    # "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4130348"
                    match = re.search(r"(PMC\d+)", raw_pmcid, re.IGNORECASE)
                    if match:
                        pmcid = match.group(1).upper()
                    else:
                        # fall back to any trailing digits (no PMC prefix
                        # present in the source string)
                        digits = re.findall(r"(\d+)$", raw_pmcid)
                        if digits:
                            pmcid = f"PMC{digits[-1]}"

                ##########################################
                # Debug
                ##########################################

                if DEBUG:

                    logger.info("\n--------------------------")

                    logger.info(
                        item.get(
                            "display_name",
                            ""
                        )
                    )

                    logger.info(
                        "PDF:",
                        pdf_url
                    )

                    logger.info("PMCID:", pmcid)

                    logger.info("--------------------------")

                ##########################################
                # Paper
                ##########################################

                paper = PaperResult(

                    paper_id=item.get(
                        "id",
                        ""
                    ).split("/")[-1],

                    title=item.get(
                        "display_name",
                        ""
                    ),

                    authors=authors,

                    abstract="",

                    published=str(
                        item.get(
                            "publication_year",
                            ""
                        )
                    ),

                    journal=journal,

                    doi=item.get(
                        "doi",
                        ""
                    ),

                    citation_count=item.get(
                        "cited_by_count",
                        0
                    ),

                    url=item.get(
                        "id",
                        ""
                    ),

                    pdf_url=pdf_url,

                    pmcid=pmcid,

                    source=self.source_name

                )

                papers.append(paper)

            except Exception as e:

                logger.info(
                    "OpenAlex skipped one paper:",
                    e
                )

                continue

        return papers
