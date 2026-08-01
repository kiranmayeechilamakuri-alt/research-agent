"""
PDF Download Agent
------------------
Downloads PDFs from all supported search providers.

Fallback chain per paper, in order:
    1. paper.pdf_url as returned by the source provider
    2. Unpaywall (by DOI) - finds a legal open-access copy if the
       publisher's own link is paywalled/blocked
    3. PMC full text (by PMCID) - NIH-mandated open access copy

Also enforces a per-source cap so the final downloaded set isn't
dominated by whichever provider happens to have the best raw PDF
hit-rate (typically arXiv), even when the ranked list is skewed
toward paywalled journal sources.
"""

import os
import requests
from typing import List, Optional

from config import PDF_DIR
from agents.base import PaperResult
from utils.logger import logger

UNPAYWALL_EMAIL = os.getenv("UNPAYWALL_EMAIL", "research-assistant@example.com")


class PDFDownloadAgent:

    def __init__(self, max_per_source_ratio: float = 0.4):
        """
        max_per_source_ratio: no single provider may contribute more
        than this fraction of the final downloaded set (0.4 = 40%).
        Set to 1.0 to disable the cap entirely.
        """
        os.makedirs(PDF_DIR, exist_ok=True)
        self.max_per_source_ratio = max_per_source_ratio

    # ------------------------------------------------------------------
    # Fallback URL resolution
    # ------------------------------------------------------------------

    def _unpaywall_url(self, doi: str) -> Optional[str]:
        if not doi:
            return None
        try:
            resp = requests.get(
                f"https://api.unpaywall.org/v2/{doi}",
                params={"email": UNPAYWALL_EMAIL},
                timeout=10,
            )
            if resp.status_code != 200:
                return None
            data = resp.json()
            best = data.get("best_oa_location") or {}
            return best.get("url_for_pdf") or best.get("url")
        except Exception:
            return None

    def _pmc_url(self, pmcid: str) -> Optional[str]:
        if not pmcid:
            return None
        pmcid = pmcid if pmcid.upper().startswith("PMC") else f"PMC{pmcid}"
        # CONFIRMED WORKING via real pipeline logs: every paper carrying
        # this exact URL pattern downloaded successfully (8/8). The old
        # ptpmcrender.fcgi endpoint is fully dead - Europe PMC's server
        # now actively drops the connection (RemoteDisconnected) rather
        # than erroring, confirming the March 2026 decommission.
        return f"https://europepmc.org/articles/{pmcid}?pdf=render"

    def _candidate_urls(self, paper: PaperResult) -> List[str]:

        candidates = []

        ####################################################
        # Original provider
        ####################################################

        if paper.pdf_url:
            candidates.append(paper.pdf_url)

        ####################################################
        # Unpaywall
        ####################################################

        doi = getattr(paper, "doi", None)

        if doi:

            url = self._unpaywall_url(doi)

            if url:
                candidates.append(url)

        ####################################################
        # PMCID
        ####################################################

        pmcid = getattr(paper, "pmcid", None)

        if pmcid:

            url = self._pmc_url(pmcid)

            if url:
                candidates.append(url)

        ####################################################
        # Remove duplicates
        ####################################################

        candidates = list(dict.fromkeys(candidates))

        ####################################################
        # Rank URLs
        ####################################################

        def score(url):

            if not url:
                return 0

            url = url.lower()

            if "arxiv.org/pdf/" in url:
                return 100

            if url.endswith(".pdf"):
                return 95

            if "core.ac.uk" in url:
                return 90

            if "pdf=render" in url:
                return 92  # CONFIRMED WORKING - see _pmc_url() note above

            if "blobtype=pdf" in url:
                return 5  # decommissioned - server actively drops the connection

            if "pmc.ncbi.nlm.nih.gov" in url or "www.ncbi.nlm.nih.gov/pmc" in url:
                return 15  # confirmed broken - serves HTML wrapper, not a PDF

            if "pmc" in url:
                return 85

            if "doi.org" in url:
                return 20

            return 40

        candidates.sort(
            key=score,
            reverse=True
        )

        return candidates

    # ------------------------------------------------------------------
    # Single-paper download attempt (tries each candidate URL in order)
    # ------------------------------------------------------------------

    def _try_download(self, paper: PaperResult, filepath: str) -> bool:

        logger.info("Entering _try_download()")
        urls = self._candidate_urls(paper)
        logger.info(f"Found {len(urls)} candidate URLs")
        logger.info("")
        logger.info(f"Candidate URLs for: {paper.title[:60]}")

        for u in urls:
            logger.info(f"    {u}")

        for url in urls:  # NEW: reuses the list computed above instead of
                           # re-calling _candidate_urls() a second time
                           # (which was hitting the Unpaywall API twice per
                           # paper - wasteful, and a second call could
                           # transiently fail/rate-limit even when the
                           # first one worked)
            try:
                response = requests.get(
                    url,
                    timeout=30,
                    allow_redirects=True,
                    headers={"User-Agent": "Mozilla/5.0"},
                )
                response.raise_for_status()

                # NEW: check the actual file signature FIRST. Many
                # servers (direct file hosts, some publisher CDNs) serve
                # genuinely valid PDFs under a generic Content-Type like
                # application/octet-stream instead of application/pdf.
                # The old code gated on Content-Type before ever checking
                # the bytes, so valid PDFs with a "wrong" header were
                # thrown away as false negatives.
                if response.content.startswith(b"%PDF"):
                    with open(filepath, "wb") as f:
                        f.write(response.content)
                    return True

                content_type = response.headers.get("Content-Type", "")
                logger.info(f"  [SKIP] {url[:70]} -> not a PDF "
                      f"(Content-Type: {content_type}, "
                      f"signature check failed)")
                continue

            except Exception as e:
                logger.info(f"  [FAILED] {url[:70]} -> {e}")
                continue

        return False

    # ------------------------------------------------------------------
    # Main entry point
    # ------------------------------------------------------------------

    def download(
        self,
        papers: List[PaperResult],
        max_downloads: int = None
    ) -> List[PaperResult]:

        downloaded = []
        downloaded_ids = set()
        source_counts = {}
        cap = None

        if (
            max_downloads is not None
            and self.max_per_source_ratio < 1.0
        ):
            cap = max(
                1,
                int(max_downloads * self.max_per_source_ratio)
            )

        attempted = 0
        successful = 0

        for paper in papers:
            if paper.paper_id in downloaded_ids:
                continue

            if (
                max_downloads is not None
                and successful >= max_downloads
            ):
                break

            attempted += 1
            logger.info("-" * 80)
            logger.info(f"Paper #{attempted}")
            logger.info(f"Source : {paper.source}")
            logger.info(f"Title  : {paper.title}")
            logger.info(f"Progress: {successful}/{max_downloads} PDFs downloaded")

            # Enforce per-source cap so one provider can't dominate
            if cap is not None and source_counts.get(paper.source, 0) >= cap:
                logger.info(
                    f"[SKIP SOURCE CAP] {paper.source} "
                    f"({source_counts[paper.source]}/{cap})"
                )
                continue

            if not paper.pdf_url and not getattr(paper, "doi", None) and not getattr(paper, "pmcid", None):
                logger.info(f"[SKIP] {paper.title[:60]} (no PDF URL, DOI, or PMCID)")
                continue

            safe_name = paper.paper_id.replace("/", "_").replace(":", "_")
            filepath = os.path.join(PDF_DIR, f"{safe_name}.pdf")

            if os.path.exists(filepath):
                paper.local_pdf_path = filepath
                downloaded.append(paper)
                downloaded_ids.add(paper.paper_id)
                successful += 1
                source_counts[paper.source] = (
                    source_counts.get(paper.source, 0) + 1
                )
                logger.info(f"[EXISTS] {paper.title[:60]}")
                continue

            logger.info(
                f"Progress: {successful}/{max_downloads} PDFs downloaded "
                f"({attempted} papers checked)"
            )

            logger.info(f"Downloading {paper.source}: {paper.title[:60]}")

            success = self._try_download(paper, filepath)

            if success:
                paper.local_pdf_path = filepath
                downloaded.append(paper)
                downloaded_ids.add(paper.paper_id)
                successful += 1
                source_counts[paper.source] = (
                    source_counts.get(paper.source, 0) + 1
                )

            else:
                logger.info(f"Failed all candidates: {paper.title[:60]}")

        logger.info("=" * 60)
        logger.info("DOWNLOAD SUMMARY")
        logger.info("=" * 60)

        logger.info(f"Ranked Papers      : {len(papers)}")
        logger.info(f"Papers Checked     : {attempted}")
        logger.info(f"Requested PDFs     : {max_downloads}")
        logger.info(f"Downloaded PDFs    : {successful}")
        logger.info(f"Success Rate       : {successful}/{attempted}")

        if successful < max_downloads:
            logger.warning(
                f"Target not reached. Missing {max_downloads - successful} PDFs."
            )

        logger.info("=" * 60)
        for src, count in sorted(source_counts.items()):
            logger.info(f"  {src:<20}: {count}")
        logger.info("=" * 60)

        return downloaded