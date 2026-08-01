from config import MOCK_MODE
from coordinator import build_graph

from agents.rag_agent import RAGAgent

import threading
import logging
from mock_data import MOCK_RESULT

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ResearchService:

    def __init__(self):

        self.graph = build_graph()

        self.rag = RAGAgent()

        self.ready = False

        # NEW: guards against overlapping /build calls racing on the
        # shared vector store (double-click, React StrictMode double
        # firing, client-side retry-on-timeout, concurrent tabs, etc.)
        self._build_lock = threading.Lock()

    ##########################################################

    def build_knowledge_base(
        self,
        topic: str,
        max_papers: int = 5
    ):
        if MOCK_MODE:
            logger.info("MOCK_MODE is enabled. Returning mock data.")
            return MOCK_RESULT

        # NEW: reject overlapping builds instead of racing on the
        # shared Chroma collection
        if not self._build_lock.acquire(blocking=False):
            logger.warning("Build already in progress - rejecting overlapping request")
            return {"error": "A build is already in progress. Please wait for it to finish."}

        try:
            state = {
                "topic": topic,
                "question": "",
                "max_papers": max_papers,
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

            logger.info("Running LangGraph Pipeline")

            # NEW: catch pipeline failures so they surface as a
            # visible {"error": ...} response instead of a silent
            # 500 that leaves the UI frozen mid-pipeline
            try:
                final_state = self.graph.invoke(state)
            except Exception as e:
                logger.exception("Pipeline failed")
                try:
                    from utils.status_manager import publish
                    publish("Pipeline", f"Failed: {e}")
                except Exception:
                    pass
                return {"error": str(e)}

            self.rag = RAGAgent()
            self.ready = True
            return final_state

        finally:
            self._build_lock.release()

    ##########################################################

    def ask_question(
        self,
        question: str
    ):

        if not self.ready:

            return {

                "answer": "Knowledge base has not been built yet."

            }

        return self.rag.answer(question)
