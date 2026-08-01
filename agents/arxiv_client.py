"""
arXiv Search Client
-------------------
Searches arXiv and downloads PDFs.
"""

import os
import requests
import arxiv

from config import PDF_DIR
from agents.base import BaseSearchClient, PaperResult


class ArxivSearchClient(BaseSearchClient):

    source_name = "arXiv"

    def __init__(self):

        self.client = arxiv.Client()

    def search(self, query: str, max_results: int = 5):

        search = arxiv.Search(
            query=query,
            max_results=max_results,
            sort_by=arxiv.SortCriterion.Relevance,
        )

        papers = []

        for r in self.client.results(search):

            paper = PaperResult(

                paper_id=r.get_short_id(),

                title=r.title.strip().replace("\n", " "),

                authors=[a.name for a in r.authors],

                abstract=r.summary.strip().replace("\n", " "),

                published=str(r.published.date()),

                journal="arXiv",

                url=f"https://arxiv.org/abs/{r.get_short_id()}",

                pdf_url=f"https://arxiv.org/pdf/{r.get_short_id()}.pdf",

                source=self.source_name,

                
                

            )
            
            print("=" * 80)
            print("Entry ID :", r.entry_id)
            print("Short ID :", r.get_short_id())
            
            print("ARXIV CLIENT")
            print("Paper ID :", paper.paper_id)
            print("PDF URL  :", paper.pdf_url)
            print("=" * 80)
            print("Generated PDF URL:", paper.pdf_url)

            # self.download_pdf(paper)

            papers.append(paper)

        return papers
    
    

    def download_pdf(self, paper: PaperResult):

        safe_id = paper.paper_id.replace("/", "_")

        filename = f"{safe_id}.pdf"

        filepath = os.path.join(PDF_DIR, filename)
        
        print("\n" + "=" * 80)
        print("Paper ID :", paper.paper_id)
        print("PDF URL  :", paper.pdf_url)
        print("=" * 80)

        if not os.path.exists(filepath):

            response = requests.get(
                paper.pdf_url,
                timeout=60
            )

            response.raise_for_status()

            with open(filepath, "wb") as f:

                f.write(response.content)

        paper.local_pdf_path = filepath