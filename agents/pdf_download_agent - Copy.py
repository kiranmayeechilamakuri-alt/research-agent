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
        # NOTE: https://www.ncbi.nlm.nih.gov/pmc/articles/{pmcid}/pdf/ now
        # serves an HTML viewer wrapper instead of a raw PDF stream, so it
        # gets rejected by the content-type check below every time. Europe
        # PMC's render endpoint is built specifically to return the actual
        # PDF bytes for open-access articles.
        return f"https://europepmc.org/backend/ptpmcrender.fcgi?accid={pmcid}&blobtype=pdf"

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

            if "blobtype=pdf" in url:
                return 98

            if url.endswith(".pdf"):
                return 95

            if "core.ac.uk" in url:
                return 90

            if "europepmc" in url:
                return 88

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
        urls = self._candidate_urls(paper)

        logger.info("")
        logger.info(f"Candidate URLs for: {paper.title[:60]}")

        for u in urls:
            logger.info("   ", u)

        # for url in urls:
        
        
        
        for url in self._candidate_urls(paper):
            try:
                response = requests.get(
                    url,
                    timeout=30,
                    allow_redirects=True,
                    headers={"User-Agent": "Mozilla/5.0"},
                )
                response.raise_for_status()

                content_type = response.headers.get("Content-Type", "")
                if "pdf" not in content_type.lower():
                    logger.info(f"  [SKIP] {url[:70]} -> not a PDF ({content_type})")
                    continue

                if not response.content.startswith(b"%PDF"):
                    logger.info(f"  [SKIP] {url[:70]} -> invalid PDF signature")
                    continue

                with open(filepath, "wb") as f:
                    f.write(response.content)
                return True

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
        source_counts = {}
        cap = None
        if max_downloads is not None and self.max_per_source_ratio < 1.0:
            cap = max(1, int(max_downloads * self.max_per_source_ratio))

        for paper in papers:

            if max_downloads is not None and len(downloaded) >= max_downloads:
                break

            # Enforce per-source cap so one provider can't dominate
            if cap is not None and source_counts.get(paper.source, 0) >= cap:
                continue

            if not paper.pdf_url and not getattr(paper, "doi", None) and not getattr(paper, "pmcid", None):
                logger.info(f"[SKIP] {paper.title[:60]} (no PDF URL, DOI, or PMCID)")
                continue

            safe_name = paper.paper_id.replace("/", "_").replace(":", "_")
            filepath = os.path.join(PDF_DIR, f"{safe_name}.pdf")

            if os.path.exists(filepath):
                paper.local_pdf_path = filepath
                downloaded.append(paper)
                source_counts[paper.source] = source_counts.get(paper.source, 0) + 1
                continue

            logger.info(f"Downloading {paper.source}: {paper.title[:60]}")
            success = self._try_download(paper, filepath)

            if success:
                paper.local_pdf_path = filepath
                downloaded.append(paper)
                source_counts[paper.source] = source_counts.get(paper.source, 0) + 1
            else:
                logger.info(f"Failed all candidates: {paper.title[:60]}")

        logger.info("")
        logger.info("=" * 60)
        logger.info(f"Requested PDFs : {max_downloads}")
        logger.info(f"Downloaded PDFs: {len(downloaded)}")
        logger.info("Per-source breakdown:")
        for src, count in sorted(source_counts.items()):
            logger.info(f"  {src:<20}: {count}")
        logger.info("=" * 60)

        return downloaded
