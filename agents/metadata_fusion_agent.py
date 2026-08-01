"""
Metadata Fusion Agent
---------------------

Merges duplicate papers from multiple providers.

Features

✓ DOI normalization
✓ Title normalization
✓ Fuzzy title matching
✓ Metadata enrichment
"""

import re

from difflib import SequenceMatcher

from typing import List

from agents.base import PaperResult
from utils.logger import logger

class MetadataFusionAgent:

    ############################################################

    def normalize_doi(self, doi):

        if not doi:

            return None

        doi = doi.lower().strip()

        doi = doi.replace(

            "https://doi.org/",

            ""

        )

        doi = doi.replace(

            "http://doi.org/",

            ""

        )

        doi = doi.replace(

            "doi:",

            ""

        )

        return doi.strip()

    ############################################################

    def normalize_title(self, title):

        if not title:

            return ""

        title = title.lower()

        title = re.sub(

            r"[^\w\s]",

            " ",

            title

        )

        title = re.sub(

            r"\s+",

            " ",

            title

        )

        return title.strip()

    ############################################################

    def similar(self, a, b):

        return (

            SequenceMatcher(

                None,

                a,

                b

            ).ratio()

            >= 0.92

        )

    ############################################################

    def metadata_score(self, paper):

        score = 0

        if paper.abstract:
            score += 3

        if paper.doi:
            score += 3

        if getattr(paper, "pmcid", None):
            score += 2

        if paper.pdf_url:
            score += 2

        if paper.journal:
            score += 1

        if paper.authors:
            score += 1

        return score

    ############################################################

    def fuse(

        self,

        papers: List[PaperResult]

    ) -> List[PaperResult]:

        merged = {}

        ########################################################

        for paper in papers:

            doi = self.normalize_doi(

                paper.doi

            )

            title = self.normalize_title(

                paper.title

            )

            ####################################################
            # DOI Match
            ####################################################

            key = doi if doi else title

            ####################################################
            # Fuzzy title search
            ####################################################

            if key not in merged:

                found = False

                if not doi:

                    for k in merged:

                        if self.similar(

                            k,

                            title

                        ):

                            key = k

                            found = True

                            break

                if not found:

                    merged[key] = paper

                    continue

            ####################################################
            # Merge
            ####################################################

            existing = merged[key]

            ####################################################
            # Richer metadata wins
            ####################################################

            if self.metadata_score(

                paper

            ) > self.metadata_score(

                existing

            ):

                better = paper

                other = existing

            else:

                better = existing

                other = paper

            ####################################################
            # Fill missing fields
            ####################################################

            if not better.abstract:

                better.abstract = other.abstract

            if not better.journal:

                better.journal = other.journal

            if not better.doi:

                better.doi = other.doi

            if not getattr(

                better,

                "pmcid",

                None

            ):

                better.pmcid = getattr(

                    other,

                    "pmcid",

                    None

                )

            if not better.pdf_url:

                better.pdf_url = other.pdf_url

            if not better.url:

                better.url = other.url

            if (

                len(

                    better.authors

                )

                <

                len(

                    other.authors

                )

            ):

                better.authors = other.authors

            if (

                getattr(

                    other,

                    "citation_count",

                    0

                )

                >

                getattr(

                    better,

                    "citation_count",

                    0

                )

            ):

                better.citation_count = (

                    other.citation_count

                )

            merged[key] = better

        ########################################################

        logger.info("")

        logger.info("=" * 60)

        logger.info("Metadata Fusion")

        logger.info("=" * 60)

        logger.info(

            f"Input Papers : {len(papers)}"

        )

        logger.info(

            f"Merged Papers: {len(merged)}"

        )

        logger.info(

            f"Duplicates Removed: "

            f"{len(papers)-len(merged)}"

        )

        logger.info("=" * 60)

        return list(

            merged.values()

        )