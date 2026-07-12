from config import MOCK_MODE
from coordinator import build_graph

# from config import FAST_PAPER_GENERATION

from agents.rag_agent import RAGAgent

# from agents.paper_generation.paper_orchestrator import PaperOrchestrator
# from agents.paper_generation.fast_paper_generator import FastPaperGenerator

import logging
import threading
from mock_data import MOCK_RESULT

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ResearchService:

    def __init__(self):

        self.graph = build_graph()

        self.rag = RAGAgent()

        # self.paper_orchestrator = PaperOrchestrator()

        # self.fast_generator = FastPaperGenerator()

        self.ready = False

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
        
        if not self._build_lock.acquire(blocking=False):
            logger.warning("Build already in progress — rejecting overlapping request")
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
            final_state = self.graph.invoke(state)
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