# Multi-Agent Research Assistant — Vertical Slice

This is a working implementation of the core spine of your architecture diagram:

```
User topic/question
    -> Search Agent        (arXiv API, downloads PDFs)
    -> PDF Parsing Agent   (PyMuPDF, chunks text)
    -> Vector Database     (ChromaDB, local embeddings)
    -> RAG Retrieval       (top-k similarity search)
    -> Synthesis           (Claude answers with citations)
```

Orchestrated as a **LangGraph** state machine (`coordinator.py`), so each
stage is an explicit node with a shared, typed state object flowing
between them. This is the pattern you'll extend for the rest of the
diagram (Dataset Agent, Code Agent, Cross-Paper Reasoning, Gap
Discovery, Experiment Planner, Survey Generator).

## Setup

```bash
cd research-assistant
pip install -r requirements.txt
cp .env.example .env
# edit .env and add your ANTHROPIC_API_KEY
```

Get a key at https://console.anthropic.com if you don't have one.

## Run it

```bash
python main.py "retrieval augmented generation for scientific papers" \
               "How do RAG systems handle multi-document reasoning?" 4
```

Args: `<search topic>` `<question to ask about the papers>` `<max papers, default 3>`

First run will:
1. Query arXiv and download PDFs into `data/pdfs/`
2. Parse + chunk them
3. Embed chunks into `data/vectordb/` (persists across runs — you don't
   re-download/re-index papers you've already fetched unless you clear it)
4. Retrieve relevant chunks for your question and ask Claude to
   synthesize a cited answer

You can also run each agent standalone for debugging — every file has
an `if __name__ == "__main__":` block:

```bash
python agents/search_agent.py     # test search + download only
python agents/pdf_parser.py path/to/file.pdf   # test parsing only
python agents/vector_store.py     # check what's indexed
python agents/rag_agent.py        # test retrieval + synthesis
```

## Project layout

```
research-assistant/
├── config.py              # env vars, paths, chunk sizes
├── coordinator.py         # LangGraph state machine (the "Research Coordinator Agent")
├── main.py                # CLI entry point
├── agents/
│   ├── search_agent.py    # arXiv search + PDF download
│   ├── pdf_parser.py      # text extraction + chunking
│   ├── vector_store.py    # ChromaDB wrapper
│   └── rag_agent.py       # retrieval + Claude synthesis
├── data/
│   ├── pdfs/               # downloaded papers
│   └── vectordb/           # persisted ChromaDB
└── requirements.txt
```

## Notes on choices made for you

- **Embeddings**: using ChromaDB's built-in `DefaultEmbeddingFunction`
  (a local ONNX export of all-MiniLM-L6-v2) instead of
  sentence-transformers/torch directly — same model, much lighter
  install, no GPU needed, works fully offline after first download.
- **LLM**: Claude via the Anthropic SDK. Swap the model string in
  `.env` (`CLAUDE_MODEL`) if you want to try a different Claude model.
- **Chunking**: simple sliding-window character chunker
  (`config.CHUNK_SIZE` / `CHUNK_OVERLAP`). Good enough to start; swap
  for a semantic/section-aware chunker later if retrieval quality
  needs it.

## Extending toward the full architecture

The natural next nodes to add to `coordinator.py`, in order of how
much they build on what's here:

1. **Dataset Agent / Code Agent** — same pattern as `search_agent.py`,
   just hitting Kaggle/HF Datasets/GitHub APIs instead of arXiv, and
   parallel to the Search Agent in the graph (LangGraph supports
   fan-out/fan-in — you'd add them as sibling nodes both feeding into
   parsing/indexing).
2. **Cross-Paper Reasoning** — a node that calls the RAG agent
   multiple times with different sub-questions, then asks Claude to
   compare/contrast the answers across papers.
3. **Research Gap Discovery** — prompt-engineering heavy: retrieve
   broadly across the corpus, ask Claude to identify what's *not*
   covered rather than what is.
4. **Experiment Planner** — takes the gap analysis output and asks
   Claude to propose a study design, with tool-calling to check
   dataset/compute feasibility against what the Dataset/Code agents found.
5. **Literature Survey Generator / Final Report** — a node that pulls
   everything accumulated in `ResearchState` and asks Claude to draft
   a structured survey (I can wire this up to produce an actual
   Word/PDF document, not just Markdown — happy to add that next).

Want me to build any of these next, or wire up a Streamlit UI on top
of this so you're not running everything from the CLI?
