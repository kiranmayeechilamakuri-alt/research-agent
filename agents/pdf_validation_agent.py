"""
PDF Validation Agent
--------------------
Validates PDF URLs before downloading.

Checks:
1. URL exists
2. HTTP 200
3. Content-Type is PDF
4. Retries once on failure

Returns only papers with valid PDF URLs.
"""

from typing import List
import requests

from agents.base import PaperResult
from utils.logger import logger

class PDFValidationAgent:

    def __init__(self, timeout: int = 8):

        self.timeout = timeout

    ########################################################

    def validate(
        self,
        papers: List[PaperResult]
    ) -> List[PaperResult]:

        valid = []

        logger.info("")
        logger.info("=" * 60)
        logger.info("Validating PDF URLs")
        logger.info("=" * 60)

        for paper in papers:

            if not paper.pdf_url:
                continue

            # Retry twice before giving up
            for attempt in range(2):

                response = None

                try:

                    response = requests.get(

                        paper.pdf_url,

                        stream=True,

                        allow_redirects=True,

                        timeout=self.timeout,

                        headers={

                            "User-Agent": "Mozilla/5.0"

                        }

                    )

                    content_type = response.headers.get(

                        "Content-Type",

                        ""

                    ).lower()

                    ##################################################
                    # Validation
                    ##################################################

                    if response.status_code == 200:

                        if (

                            "pdf" in content_type

                            or paper.pdf_url.lower().endswith(".pdf")

                        ):

                            valid.append(paper)

                            logger.info(

                                f"[OK]   {paper.title[:70]}"

                            )

                        else:

                            logger.info(

                                f"[SKIP] {paper.title[:70]} "

                                f"(Not PDF: {content_type})"

                            )

                    else:

                        logger.info(

                            f"[SKIP] {paper.title[:70]} "

                            f"(HTTP {response.status_code})"

                        )

                    break

                except Exception as e:

                    # Retry only once
                    if attempt == 1:

                        logger.info(

                            f"[FAIL] {paper.title[:70]}"

                        )

                        logger.info(

                            type(e).__name__,

                            e

                        )

                finally:

                    if response is not None:

                        response.close()

        logger.info("")
        logger.info("=" * 60)
        logger.info(f"Total Papers : {len(papers)}")
        logger.info(f"Valid PDFs   : {len(valid)}")
        logger.info(f"Skipped      : {len(papers) - len(valid)}")
        logger.info("=" * 60)

        return valid