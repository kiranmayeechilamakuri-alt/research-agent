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


class PDFValidationAgent:

    def __init__(self, timeout: int = 8):

        self.timeout = timeout

    ########################################################

    def validate(
        self,
        papers: List[PaperResult]
    ) -> List[PaperResult]:

        valid = []

        print()
        print("=" * 60)
        print("Validating PDF URLs")
        print("=" * 60)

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

                            print(

                                f"[OK]   {paper.title[:70]}"

                            )

                        else:

                            print(

                                f"[SKIP] {paper.title[:70]} "

                                f"(Not PDF: {content_type})"

                            )

                    else:

                        print(

                            f"[SKIP] {paper.title[:70]} "

                            f"(HTTP {response.status_code})"

                        )

                    break

                except Exception as e:

                    # Retry only once
                    if attempt == 1:

                        print(

                            f"[FAIL] {paper.title[:70]}"

                        )

                        print(

                            type(e).__name__,

                            e

                        )

                finally:

                    if response is not None:

                        response.close()

        print()
        print("=" * 60)
        print(f"Total Papers : {len(papers)}")
        print(f"Valid PDFs   : {len(valid)}")
        print(f"Skipped      : {len(papers) - len(valid)}")
        print("=" * 60)

        return valid