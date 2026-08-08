"""
RAG Retrieval + Synthesis Agent
--------------------------------
Retrieves top-k chunks from the vector store for a question, then asks
the LLM to synthesize a grounded answer, citing which paper each claim
came from.
"""

from typing import List, Dict
from openai import OpenAI

from config import GROQ_API_KEY, GROQ_MODEL
from agents.vector_store import VectorStore
from agents.evidence_analyzer import EvidenceAnalyzer
from utils.logger import logger
from agents.intent_detection_agent import IntentDetectionAgent

SYSTEM_PROMPT = """
You are a research synthesis assistant.

You will be given a question and a set of retrieved passages,
each tagged with the paper title it came from.

Answer the question using ONLY the retrieved passages.

For every claim, cite the paper title in brackets.

Example:
[Attention Is All You Need]

If the passages don't contain enough information,
clearly state that instead of inventing facts.
"""


class RAGAgent:

    def __init__(self, vector_store: VectorStore = None):

        self.store = vector_store or VectorStore()
        self.analyzer = EvidenceAnalyzer()
        self.intent_detector = IntentDetectionAgent()
        self.client = OpenAI(
            api_key=GROQ_API_KEY,
            base_url="https://api.groq.com/openai/v1"
        )

        self.model = GROQ_MODEL

    def retrieve(self, question: str) -> List[Dict]:

        intent = self.intent_detector.detect(question)

        logger.info("=" * 60)
        logger.info("Intent Detection")
        logger.info("=" * 60)
        logger.info(f"Intent              : {intent.intent}")
        logger.info(f"Retrieval K         : {intent.retrieval_k}")
        logger.info(f"Chunks per Paper    : {intent.max_chunks_per_paper}")
        logger.info("=" * 60)

        return self.store.query(
            query_text=question,
            n_results=intent.retrieval_k,
            max_chunks_per_paper=intent.max_chunks_per_paper
        )

    def build_context(self, hits: List[Dict]) -> str:

        blocks = []

        for h in hits:

            title = h["metadata"].get("paper_title", "Unknown")
            authors = h["metadata"]["authors"]
            published = h["metadata"]["published"]
            summary = h["metadata"]["summary"]
            page = h["metadata"].get("page", "?")
            text = h["text"]        

            blocks.append(
                f"""
                ###############################

                Paper Title: {title}

                Authors: {authors}

                Published: {published}

                Abstract:
                {summary}

                Page: {page}

                Content:
                {text}

                ###############################
                """
            )

        return "\n\n-------------------------\n\n".join(blocks)

    def answer(self, question: str) -> Dict:

        hits = self.retrieve(question)

        if len(hits) == 0:

            return {
                "answer": "No indexed papers found.",
                "sources": [],
                "confidence": 0,

                "confidence_level": "Low",

                "reason": "No retrieved evidence."
            }
        # ------------------------------------------
        # Evidence Analysis
        # ------------------------------------------

        analysis = self.analyzer.analyze(hits)
        logger.info("\n========== Evidence Analysis ==========")
        logger.info(f"Confidence Score   : {analysis.confidence_score}")
        logger.info(f"Confidence Level   : {analysis.confidence_level}")
        logger.info(f"Allow Answer       : {analysis.allow_answer}")
        logger.info(f"Retrieved Chunks   : {analysis.retrieved_chunks}")
        logger.info(f"Unique Papers      : {analysis.unique_papers}")
        logger.info(f"Average Similarity : {analysis.average_similarity}")
        logger.info(f"Maximum Similarity : {analysis.maximum_similarity}")
        logger.info(f"Reason             : {analysis.reason}")
        logger.info("=======================================\n")
        
        logger.info("=" * 60)
        logger.info("Retrieved Documents")
        logger.info("=" * 60)
        for i, hit in enumerate(hits, start=1):

            logger.info("=" * 70)

            logger.info(
                f"{i:02d}. "
                f"{hit['metadata']['paper_title'][:80]}"
            )

            logger.info(
                f"Similarity Distance : {hit['distance']:.4f}"
            )

            logger.info(
                f"Published           : "
                f"{hit['metadata'].get('published', 'Unknown')}"
            )

            logger.info("-" * 60)


        # ------------------------------------------
        # Low confidence retrieval
        # ------------------------------------------

        if not analysis.allow_answer:

            logger.warning(

                "Low confidence retrieval. "
                "Sending retrieved evidence to LLM anyway."
                )

                

        unique_hits = {}

        for hit in hits:

            title = hit["metadata"]["paper_title"]

            if title not in unique_hits:

                unique_hits[title] = hit
                
        papers = sorted(unique_hits.keys())

        context = self.build_context(
            list(unique_hits.values())
        )

        prompt = f"""
        Evidence Confidence

        {analysis.confidence_level}

        Question

        {question}

        Retrieved Passages

        {context}

        Instructions

        Use ONLY the retrieved evidence.

        You may use BOTH

        • Paper metadata
        • Retrieved content

        For comparison questions,
        compare the retrieved papers.

        For summary questions,
        summarize each retrieved paper.

        For metadata questions
        (list papers, count papers,
        publication year, authors, journals),
        answer using the retrieved metadata.

        Always cite the paper title.

        If the retrieved evidence is incomplete,
        say so explicitly.

        Do not invent facts.
        """

        response = self.client.chat.completions.create(

            model=self.model,

            messages=[

                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                },

                {
                    "role": "user",
                    "content": prompt
                }

            ],

            temperature=0.2

        )

        answer = response.choices[0].message.content.strip()

        

        return {

            "answer": answer,

            "sources": papers,
            
            "confidence": analysis.confidence_score,

            "confidence_level": analysis.confidence_level,

            "reason": analysis.reason,

            "retrieved_chunks": analysis.retrieved_chunks,

            "unique_papers": analysis.unique_papers,

            "average_similarity": analysis.average_similarity,

            "maximum_similarity": analysis.maximum_similarity


        }


if __name__ == "__main__":

    agent = RAGAgent()

    result = agent.answer(
        "What are the main challenges in multi-agent LLM coordination?"
    )

    logger.info(result["answer"])

    logger.info("\nSources")

    for p in result["sources"]:

        logger.info("-", p)