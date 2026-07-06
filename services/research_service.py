from coordinator import build_graph

# from config import FAST_PAPER_GENERATION

from agents.rag_agent import RAGAgent
import streamlit as st

# from agents.paper_generation.paper_orchestrator import PaperOrchestrator
# from agents.paper_generation.fast_paper_generator import FastPaperGenerator

import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ResearchService:

    def __init__(self):

        self.graph = build_graph()

        self.rag = RAGAgent()

        # self.paper_orchestrator = PaperOrchestrator()

        # self.fast_generator = FastPaperGenerator()

        self.ready = False

    ##########################################################

    def build_knowledge_base(
        self,
        topic: str,
        max_papers: int = 5
    ):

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

        print("=" * 70 , flush=True)
        # print("Running LangGraph Pipeline", flush=True)
        logger.info("Running LangGraph Pipeline")
        print("=" * 70, flush=True)

        # final_state = self.graph.invoke(state)
        st.session_state.agent_status["Search Agent"] = "Running"

        st.session_state.agent_status["PDF Parser"] = "Waiting"

        st.session_state.agent_status["Vector Store"] = "Waiting"

        st.session_state.agent_status["Literature Review"] = "Waiting"

        st.session_state.agent_status["Cross-Paper"] = "Waiting"

        st.session_state.agent_status["Research Gap"] = "Waiting"

        st.session_state.agent_status["RAG"] = "Waiting"

        # final_state = self.graph.invoke(state)
        print(">>> Invoking LangGraph...", flush=True)

        final_state = self.graph.invoke(state)

        print(">>> LangGraph Finished", flush=True)

        st.session_state.agent_status["Search Agent"] = "Completed"

        st.session_state.agent_status["PDF Parser"] = "Completed"

        st.session_state.agent_status["Vector Store"] = "Completed"

        st.session_state.agent_status["Literature Review"] = "Completed"

        st.session_state.agent_status["Cross-Paper"] = "Completed"

        st.session_state.agent_status["Research Gap"] = "Completed"

        st.session_state.agent_status["RAG"] = "Ready"
        # #######################################################
        # # Paper Generation
        # #######################################################

        # if FAST_PAPER_GENERATION:

        #     print("=" * 70)
        #     print("FAST PAPER GENERATION")
        #     print("=" * 70)

        #     final_state["paper"] = self.fast_generator.run(

        #         topic=topic,

        #         literature_review=final_state["literature_review"],

        #         cross_paper_analysis=final_state["cross_paper_analysis"],

        #         research_gaps=final_state["research_gaps"]

        #     )

        # else:

        #     print("=" * 70)
        #     print("MULTI-AGENT PAPER GENERATION")
        #     print("=" * 70)

        #     paper = self.paper_orchestrator.generate(

        #         topic=topic,

        #         literature_review=final_state["literature_review"],

        #         cross_paper_analysis=final_state["cross_paper_analysis"],

        #         research_gaps=final_state["research_gaps"]

        #     )

        #     final_state["title"] = paper["title"]

        #     final_state["abstract"] = paper["abstract"]

        #     final_state["introduction"] = paper["introduction"]

        #     final_state["methodology"] = paper["methodology"]

        #     final_state["future_work"] = paper["future_work"]

        #     final_state["conclusion"] = paper["conclusion"]

        #     final_state["paper"] = paper["paper"]

        # #######################################################

        self.ready = True

        return final_state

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