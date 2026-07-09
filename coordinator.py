"""
Research Coordinator Agent
---------------------------
LangGraph state machine that wires together the vertical slice:

    User topic
        -> Search Agent      (find papers on arXiv, download PDFs)
        -> PDF Parsing Agent (extract + chunk text)
        -> Vector Store      (embed + index chunks)
        -> RAG Agent         (retrieve + synthesize an answer to the user's question)

This is the "spine" the diagram's other agents (Dataset, Code,
Cross-Paper Reasoning, Gap Discovery, Experiment Planner, Survey
Generator) will attach to later as additional graph nodes.
"""
from typing import TypedDict, List, Dict, Any
from langgraph.graph import StateGraph, END

from agents.search_agent import SearchAgent, PaperResult
from agents.pdf_parser import PDFParsingAgent
from agents.vector_store import VectorStore
from agents.rag_agent import RAGAgent
from agents.literature_review_agent import LiteratureReviewAgent
from agents.cross_paper_reasoning_agent import CrossPaperReasoningAgent
from agents.research_gap_agent import ResearchGapAgent
# from agents.paper_generation.paper_orchestrator import PaperOrchestrator
# from agents.master_research_agent import MasterResearchAgent
from langgraph.graph import StateGraph, END

import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

print("=" * 60, flush=True)
print("COORDINATOR IMPORTED", flush=True)
print("=" * 60, flush=True)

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

def search_node(state: ResearchState) -> Dict[str, Any]:
    logger.info("Search Agent Started")
    agent = SearchAgent(max_results=state["max_papers"])
    papers = agent.run(state["topic"], download=True)
    log = state.get("log", []) + [f"Search Agent: found {len(papers)} papers for '{state['topic']}'"]
    logger.info("Search Agent finished")
    return {"papers": papers, "log": log}


def parse_and_index_node(state: ResearchState) -> Dict[str, Any]:

    logger.info("PDF Parser Started")

    parser = PDFParsingAgent()

    store = VectorStore()

    # Clear previous topic
    store.reset_collection()

    total_chunks = 0

    for paper in state["papers"]:

        if not paper.local_pdf_path:
            continue

        chunks = parser.parse(
            paper.local_pdf_path,
            paper.paper_id,
            paper.title
        )

        store.add_chunks(chunks)

        total_chunks += len(chunks)

    log = state.get("log", []) + [
        f"PDF Parsing + Vector Store: indexed {total_chunks} chunks"
    ]

    logger.info(">>> PDF Parser Finished")

    return {
        "total_chunks": total_chunks,
        "log": log
    }

# def literature_review_node(state: ResearchState) -> Dict[str, Any]:
#     print(">>> Literature Review Started")
#     agent = LiteratureReviewAgent()

#     result = agent.generate_review(
#         topic=state["topic"],
#         k=12
#     )

#     log = state.get("log", []) + [
#         "Literature Review Agent: generated structured literature review"
#     ]

#     return {
#         "literature_review": result["review"],
#         "review_sources": result["sources"],
#         "log": log,
#     }

def literature_review_node(state: ResearchState) -> Dict[str, Any]:

    logger.info(">>> Literature Review Started")

    agent = LiteratureReviewAgent()

    result = agent.generate_review(
        topic=state["topic"],
        k=12
    )

    log = state.get("log", []) + [
        "Literature Review Agent: generated structured literature review"
    ]

    logger.info(">>> Literature Review Finished")

    return {
        "literature_review": result["review"],
        "review_sources": result["sources"],
        "log": log,
    }

# def cross_paper_node(state: ResearchState) -> Dict[str, Any]:

#     print(">>> Cross Paper Started")
#     agent = CrossPaperReasoningAgent()

#     result = agent.analyze(
#         topic=state["topic"],
#         k=15
#     )

#     log = state.get("log", []) + [
#         "Cross-Paper Reasoning Agent: analyzed relationships across papers"
#     ]

#     return {
#         "cross_paper_analysis": result["analysis"],
#         "cross_paper_sources": result["sources"],
#         "log": log
#     }


def cross_paper_node(state: ResearchState) -> Dict[str, Any]:

    logger.info(">>> Cross Paper Started")

    agent = CrossPaperReasoningAgent()

    result = agent.analyze(
        topic=state["topic"],
        k=15
    )

    log = state.get("log", []) + [
        "Cross-Paper Reasoning Agent: analyzed relationships across papers"
    ]

    logger.info(">>> Cross Paper Finished")

    return {
        "cross_paper_analysis": result["analysis"],
        "cross_paper_sources": result["sources"],
        "log": log
    }
# def research_gap_node(state: ResearchState):
#     print(">>> Research Gap Started")
#     agent = ResearchGapAgent()

#     report = agent.analyze(
#         topic=state["topic"],
#         cross_paper_analysis=state["cross_paper_analysis"]
#     )

#     log = state.get("log", []) + [
#         "Research Gap Agent: identified research gaps"
#     ]

#     return {
#         "research_gaps": report,
#         "log": log
#     }

def research_gap_node(state: ResearchState):

    logger.info(">>> Research Gap Started")

    agent = ResearchGapAgent()

    report = agent.analyze(
        topic=state["topic"],
        cross_paper_analysis=state["cross_paper_analysis"]
    )

    log = state.get("log", []) + [
        "Research Gap Agent: identified research gaps"
    ]

    logger.info(">>> Research Gap Finished")

    return {
        "research_gaps": report,
        "log": log
    }
# def paper_generator_node(state: ResearchState):

#     print(">>> Paper Generation Started")

#     paper_orchestrator = PaperOrchestrator()

#     result = paper_orchestrator.generate(

#         topic=state["topic"],

#         literature_review=state["literature_review"],

#         cross_paper_analysis=state["cross_paper_analysis"],

#         research_gaps=state["research_gaps"]

#     )

#     log = state["log"] + [

#         "Paper Orchestrator: generated complete research paper"

#     ]

#     return {

#         "title": result["title"],

#         "abstract": result["abstract"],

#         "introduction": result["introduction"],

#         "methodology": result["methodology"],

#         "future_work": result["future_work"],

#         "conclusion": result["conclusion"],

#         "paper": result["paper"],

#         "log": log

#     }


# def master_research_node(state):

#     print(">>> Master Research Agent")

#     agent = MasterResearchAgent()

#     store = VectorStore()

#     docs = store.search(

#         state["topic"],

#         k=12

#     )

#     context = "\n\n".join(

#         d.page_content

#         for d in docs

#     )

#     result = agent.run(

#         state["topic"],

#         context

#     )

#     log = state["log"] + [

#         "Master Research Agent completed"

#     ]

#     return {

#         "literature_review": result["literature_review"],

#         "cross_paper_analysis": result["cross_paper_analysis"],

#         "research_gaps": result["research_gaps"],

#         "paper": result["paper"],

#         "log": log

#     }

# def rag_node(state: ResearchState) -> Dict[str, Any]:
#     print(">>> Research Gap Started")
#     rag = RAGAgent()
#     question = state["question"] or state["topic"]
#     result = rag.answer(question, k=6)
#     log = state.get("log", []) + ["RAG Agent: synthesized answer from indexed papers"]
#     return {"answer": result["answer"], "sources": result["sources"], "log": log}

def rag_node(state: ResearchState) -> Dict[str, Any]:

    print(">>> RAG Started", flush=True)

    rag = RAGAgent()

    question = state["question"] or state["topic"]

    result = rag.answer(question, k=6)

    log = state.get("log", []) + [
        "RAG Agent: synthesized answer from indexed papers"
    ]

    print(">>> RAG Finished", flush=True)

    return {
        "answer": result["answer"],
        "sources": result["sources"],
        "log": log
    }

def build_graph():
    graph = StateGraph(ResearchState)
    graph.add_node("search", search_node)
    graph.add_node("parse_and_index", parse_and_index_node)
    graph.add_node("literature_review", literature_review_node)
    graph.add_node("rag_synthesize", rag_node)
    graph.add_node("cross_paper", cross_paper_node)
    # graph.add_node("paper_generator",paper_generator_node)
    graph.add_node("research_gap",research_gap_node)
    # graph.add_node("master_research",master_research_node)

    graph.set_entry_point("search")
    graph.add_edge("search", "parse_and_index")
    graph.add_edge("parse_and_index", "literature_review")
    graph.add_edge("literature_review", "cross_paper")
    graph.add_edge("cross_paper", "research_gap")
    graph.add_edge("research_gap","rag_synthesize")

    # graph.add_edge("paper_generator","rag_synthesize")

    # graph.add_edge("parse_and_index","master_research")

    # graph.add_edge("master_research","rag_synthesize")
    graph.add_edge("rag_synthesize", END)

    return graph.compile()


if __name__ == "__main__":

    app = build_graph()

    initial_state: ResearchState = {
        "topic": "multi-agent large language model systems",
        "question": "What are the main architectural patterns for coordinating multiple LLM agents?",
        "max_papers": 3,

        "papers": [],
        "total_chunks": 0,

        # Literature Review Agent
        "literature_review": "",
        "review_sources": [],

        # Cross-Paper Reasoning Agent
        "cross_paper_analysis": "",
        "cross_paper_sources": [],

        # RAG Agent
        "answer": "",
        "sources": [],

        "log": [],
    }

    final_state = app.invoke(initial_state)

    print("\n".join(final_state["log"]))

    print("\n" + "=" * 80)
    print("LITERATURE REVIEW")
    print("=" * 80)
    print(final_state["literature_review"])

    print("\n" + "=" * 80)
    print("CROSS-PAPER REASONING")
    print("=" * 80)
    print(final_state["cross_paper_analysis"])

    print("\n" + "=" * 80)
    print("ANSWER")
    print("=" * 80)
    print(final_state["answer"])

    print("\nSOURCES")
    print("=" * 80)

    for s in final_state["sources"]:
        print("-", s)