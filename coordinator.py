"""
Research Coordinator Agent
--------------------------
Coordinates the multi-agent research pipeline.

Pipeline:

Search Agent
    ↓
PDF Parser
    ↓
Vector Store
    ↓
Literature Review
    ↓
Cross Paper Analysis
    ↓
Research Gap Analysis
"""

from typing import TypedDict, List, Dict, Any

from langgraph.graph import StateGraph, END

from agents.search_agent import SearchAgent, PaperResult
from agents.pdf_parser import PDFParsingAgent
from agents.vector_store import VectorStore
from agents.literature_review_agent import LiteratureReviewAgent
from agents.cross_paper_reasoning_agent import CrossPaperReasoningAgent
from agents.research_gap_agent import ResearchGapAgent

from utils.status_manager import publish

import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


# ==========================================================
# LangGraph State
# ==========================================================

class ResearchState(TypedDict):

    topic: str

    question: str

    max_papers: int

    papers: List[PaperResult]

    total_chunks: int

    literature_review: str

    review_sources: List[str]

    cross_paper_analysis: str

    cross_paper_sources: List[str]

    research_gaps: str

    title: str

    abstract: str

    introduction: str

    methodology: str

    future_work: str

    conclusion: str

    paper: str

    answer: str

    sources: List[str]

    log: List[str]


# ==========================================================
# Search Agent
# ==========================================================

def search_node(state: ResearchState):

    logger.info("Search Agent Started")

    publish("Search Agent", "Running")

    agent = SearchAgent(
        max_results=state["max_papers"]
    )

    papers = agent.run(
        state["topic"],
        download=True
    )

    publish(
        "Search Agent",
        f"Completed ({len(papers)} Papers)"
    )

    logger.info("Search Agent Finished")

    return {

        "papers": papers,

        "log": state["log"] + [

            f"Found {len(papers)} papers"

        ]

    }


# ==========================================================
# PDF Parsing + Vector Store
# ==========================================================

def parse_and_index_node(state: ResearchState):

    logger.info("PDF Parser Started")

    publish("PDF Parser", "Running")

    parser = PDFParsingAgent()

    store = VectorStore()

    # Remove previous topic
    store.reset_collection()

    total_chunks = 0

    for paper in state["papers"]:

        if not paper.local_pdf_path:

            continue

        chunks = parser.parse(

            pdf_path=paper.local_pdf_path,

            paper_id=paper.paper_id,

            paper_title=paper.title,

            authors=paper.authors,

            published=paper.published,

            summary=paper.summary,

        )

        store.add_chunks(chunks)

        total_chunks += len(chunks)

    publish(

        "Vector Store",

        "Embeddings Created"

    )

    publish(

        "PDF Parser",

        f"Completed ({total_chunks} Chunks)"

    )

    logger.info("PDF Parser Finished")

    return {

        "total_chunks": total_chunks,

        "log": state["log"] + [

            f"Indexed {total_chunks} chunks"

        ]

    }


# ==========================================================
# Literature Review Agent
# ==========================================================

def literature_review_node(state: ResearchState):

    logger.info("Literature Review Started")

    publish(

        "Literature Review",

        "Running"

    )

    agent = LiteratureReviewAgent()

    result = agent.generate_review(

        topic=state["topic"],

        k=12

    )

    publish(

        "Literature Review",

        "Completed"

    )

    logger.info("Literature Review Finished")

    return {

        "literature_review": result["review"],

        "review_sources": result["sources"],

        "log": state["log"] + [

            "Literature Review Completed"

        ]

    }
    # ==========================================================
# Cross Paper Analysis
# ==========================================================

def cross_paper_node(state: ResearchState):

    logger.info("Cross Paper Started")

    publish(
        "Cross Paper",
        "Running"
    )

    agent = CrossPaperReasoningAgent()

    result = agent.analyze(
        topic=state["topic"],
        k=15
    )

    publish(
        "Cross Paper",
        "Completed"
    )

    logger.info("Cross Paper Finished")

    return {

        "cross_paper_analysis": result["analysis"],

        "cross_paper_sources": result["sources"],

        "log": state["log"] + [

            "Cross Paper Completed"

        ]

    }


# ==========================================================
# Research Gap Agent
# ==========================================================

def research_gap_node(state: ResearchState):

    logger.info("Research Gap Started")

    publish(
        "Research Gap",
        "Running"
    )

    agent = ResearchGapAgent()

    report = agent.analyze(

        topic=state["topic"],

        cross_paper_analysis=state["cross_paper_analysis"]

    )

    publish(
        "Research Gap",
        "Completed"
    )

    publish(
        "Pipeline",
        "Completed"
    )

    logger.info("Research Gap Finished")

    return {

        "research_gaps": report,

        "log": state["log"] + [

            "Research Gap Completed"

        ]

    }


# ==========================================================
# Build LangGraph
# ==========================================================

def build_graph():

    graph = StateGraph(ResearchState)

    # -------------------------
    # Nodes
    # -------------------------

    graph.add_node(
        "search",
        search_node
    )

    graph.add_node(
        "parse_and_index",
        parse_and_index_node
    )

    graph.add_node(
        "literature_review",
        literature_review_node
    )

    graph.add_node(
        "cross_paper",
        cross_paper_node
    )

    graph.add_node(
        "research_gap",
        research_gap_node
    )

    # -------------------------
    # Entry Point
    # -------------------------

    graph.set_entry_point("search")

    # -------------------------
    # Pipeline
    # -------------------------

    graph.add_edge(
        "search",
        "parse_and_index"
    )

    graph.add_edge(
        "parse_and_index",
        "literature_review"
    )

    graph.add_edge(
        "literature_review",
        "cross_paper"
    )

    graph.add_edge(
        "cross_paper",
        "research_gap"
    )

    graph.add_edge(
        "research_gap",
        END
    )

    return graph.compile()


# ==========================================================
# Local Testing
# ==========================================================

if __name__ == "__main__":

    graph = build_graph()

    state = {

        "topic": "Multi-Agent Large Language Models",

        "question": "",

        "max_papers": 3,

        "papers": [],

        "total_chunks": 0,

        "literature_review": "",

        "review_sources": [],

        "cross_paper_analysis": "",

        "cross_paper_sources": [],

        "research_gaps": "",

        "title": "",

        "abstract": "",

        "introduction": "",

        "methodology": "",

        "future_work": "",

        "conclusion": "",

        "paper": "",

        "answer": "",

        "sources": [],

        "log": []

    }

    result = graph.invoke(state)

    print("\n========== EXECUTION LOG ==========\n")

    for item in result["log"]:

        print(item)