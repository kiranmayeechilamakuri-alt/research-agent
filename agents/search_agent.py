"""
Search Agent
------------
Responsible for finding relevant papers for a research query.
Currently wraps the arXiv API. Designed so Semantic Scholar / Crossref
clients can be dropped in later as additional `search_*` methods and
merged in `run()`.
"""
from dataclasses import dataclass, field
from typing import List
import arxiv

from config import DEFAULT_MAX_PAPERS, PDF_DIR
import os
import requests
import shutil

@dataclass
class PaperResult:
    paper_id: str
    title: str
    authors: List[str]
    summary: str
    published: str
    pdf_url: str
    local_pdf_path: str = ""


class SearchAgent:
    def __init__(self, max_results: int = DEFAULT_MAX_PAPERS):
        self.max_results = max_results
        self.client = arxiv.Client()

    def search_arxiv(self, query: str) -> List[PaperResult]:
        search = arxiv.Search(
            query=query,
            max_results=self.max_results,
            sort_by=arxiv.SortCriterion.Relevance,
        )
        results = []
        for r in self.client.results(search):
            results.append(
                PaperResult(
                    paper_id=r.get_short_id(),
                    title=r.title.strip().replace("\n", " "),
                    authors=[a.name for a in r.authors],
                    summary=r.summary.strip().replace("\n", " "),
                    published=str(r.published.date()),
                    pdf_url=r.pdf_url,
                )
            )
        return results

    
    def download_pdf(self, paper: PaperResult) -> PaperResult:
        """Downloads a paper's PDF to data/pdfs and records the local path."""

        safe_id = paper.paper_id.replace("/", "_")
        filename = f"{safe_id}.pdf"
        filepath = os.path.join(PDF_DIR, filename)

        if not os.path.exists(filepath):
            response = requests.get(paper.pdf_url, timeout=60)
            response.raise_for_status()

            with open(filepath, "wb") as f:
                f.write(response.content)

        paper.local_pdf_path = filepath
        return paper
    def run(self, query: str, download: bool = True):

        if download:

            self.clear_pdf_directory()

        papers = self.search_arxiv(query)

        if download:

            papers = [

                self.download_pdf(p)

                for p in papers

            ]

        return papers
    def clear_pdf_directory(self):

        if os.path.exists(PDF_DIR):

            shutil.rmtree(PDF_DIR)

        os.makedirs(PDF_DIR, exist_ok=True)

if __name__ == "__main__":
    agent = SearchAgent(max_results=3)
    papers = agent.run("multi-agent large language model systems", download=True)
    for p in papers:
        print(f"- {p.title} ({p.published}) -> {p.local_pdf_path}")
