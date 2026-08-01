"""
PubMed Search Client
"""

from Bio import Entrez
from typing import List
import xml.etree.ElementTree as ET

from agents.base import (
    BaseSearchClient,
    PaperResult
)
from utils.logger import logger

Entrez.email = "your_email@example.com"


class PubMedClient(BaseSearchClient):

    source_name = "PubMed"

    def search(
        self,
        query: str,
        max_results: int = 10
    ) -> List[PaperResult]:

        handle = Entrez.esearch(
            db="pubmed",
            term=query,
            retmax=max_results
        )

        record = Entrez.read(handle)
        handle.close()

        ids = record["IdList"]

        if not ids:
            return []

        handle = Entrez.efetch(
            db="pubmed",
            id=",".join(ids),
            rettype="abstract",
            retmode="xml"
        )

        xml_data = handle.read()
        handle.close()

        root = ET.fromstring(xml_data)

        papers = []

        for article in root.findall(".//PubmedArticle"):

            try:

                citation = article.find("MedlineCitation")
                article_info = citation.find("Article")

                pmid = citation.findtext("PMID")

                title = article_info.findtext("ArticleTitle")

                abstract = ""

                abs_node = article_info.find("Abstract")

                if abs_node is not None:

                    abstract = " ".join(

                        t.text or ""

                        for t in abs_node.findall("AbstractText")

                    )

                authors = []

                for a in article_info.findall(".//Author"):

                    lastname = a.findtext("LastName", "")
                    firstname = a.findtext("ForeName", "")

                    name = f"{firstname} {lastname}".strip()

                    if name:
                        authors.append(name)

                year = ""

                pub_date = article_info.find(".//PubDate")

                if pub_date is not None:

                    year = pub_date.findtext("Year", "")

                journal = article_info.findtext(
                    ".//Journal/Title",
                    ""
                )

                # -----------------------------
                # Find PMCID and DOI
                # -----------------------------

                pdf_url = ""

                article_ids = article.findall(".//ArticleId")

                pmcid = ""
                doi = ""

                for aid in article_ids:

                    id_type = aid.attrib.get("IdType")

                    if id_type == "pmc" and not pmcid:
                        pmcid = aid.text

                    elif id_type == "doi" and not doi:
                        doi = aid.text

                if pmcid:

                    pdf_url = (
                        # f"https://europepmc.org/backend/ptpmcrender.fcgi?accid={pmcid}&blobtype=pdf"
                        f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/pdf/"
                    )

                logger.info("")
                logger.info(title[:70])
                logger.info("PMCID :", pmcid)
                logger.info("DOI   :", doi)
                logger.info("PDF   :", pdf_url)



                paper = PaperResult(

                    paper_id=pmid,

                    title=title,

                    authors=authors,

                    abstract=abstract,

                    published=year,

                    journal=journal,

                    doi=doi,

                    url=f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",

                    pdf_url=pdf_url,

                    pmcid=pmcid,

                    source=self.source_name

                )

                papers.append(paper)

            except Exception:
                continue

        return papers
