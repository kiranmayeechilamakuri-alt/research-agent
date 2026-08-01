"""
PDF Parsing Agent
-----------------
Extracts text from PDFs (PyMuPDF) and splits it into overlapping chunks
ready for embedding. Swap in Docling/Marker later for better layout
handling (tables, figures) without touching downstream agents.
"""
from dataclasses import dataclass
from typing import List
import fitz  # PyMuPDF

from config import CHUNK_SIZE, CHUNK_OVERLAP
from utils.logger import logger

@dataclass
class Chunk:
    chunk_id: str
    paper_id: str
    paper_title: str
    authors: str
    published: str
    summary: str
    text: str
    page: int


class PDFParsingAgent:
    def __init__(self, chunk_size: int = CHUNK_SIZE, chunk_overlap: int = CHUNK_OVERLAP):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def extract_text(self, pdf_path: str) -> List[tuple]:
        """Returns list of (page_number, text)."""
        doc = fitz.open(pdf_path)
        pages = []
        for i, page in enumerate(doc):
            text = page.get_text("text")
            if text.strip():
                pages.append((i + 1, text))
        doc.close()
        return pages

    def chunk_text(self, text: str) -> List[str]:
        """Simple sliding-window chunker on characters, word-boundary safe."""
        chunks = []
        start = 0
        n = len(text)
        while start < n:
            end = min(start + self.chunk_size, n)
            # extend to next whitespace so we don't cut mid-word
            while end < n and not text[end].isspace():
                end += 1
            chunks.append(text[start:end].strip())
            start = end - self.chunk_overlap
            if start < 0 or end == n:
                break
        return [c for c in chunks if c]

    def parse(self, pdf_path: str, paper_id: str, paper_title: str, authors: str, published: str, summary: str) -> List[Chunk]:
        pages = self.extract_text(pdf_path)
        all_chunks = []
        for page_num, page_text in pages:
            for idx, chunk in enumerate(self.chunk_text(page_text)):
                all_chunks.append(
                    Chunk(
                        chunk_id=f"{paper_id}_p{page_num}_c{idx}",
                        paper_id=paper_id,
                        paper_title=paper_title,
                        authors=", ".join(authors),
                        published=published,
                        summary=summary,
                        text=chunk,
                        page=page_num,
                    )
                )
        return all_chunks


if __name__ == "__main__":
    import sys
    agent = PDFParsingAgent()
    path = sys.argv[1] if len(sys.argv) > 1 else None
    if path:
        chunks = agent.parse(pdf_path=path,paper_id="test",paper_title="Test Paper",authors=["Test Author"],
        published="2025",
        summary="Test Summary")
        logger.info(f"Extracted {len(chunks)} chunks")
        if chunks:
            logger.info(chunks[0].text[:300])
