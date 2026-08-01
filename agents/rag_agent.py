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

        self.client = OpenAI(
            api_key=GROQ_API_KEY,
            base_url="https://api.groq.com/openai/v1"
        )

        self.model = GROQ_MODEL

    def retrieve(self, question: str, k: int = 5) -> List[Dict]:

        return self.store.query(
            question,
            n_results=k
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

    def answer(self, question: str, k: int = 5) -> Dict:

        hits = self.retrieve(question, k)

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
        print("\n========== Evidence Analysis ==========")
        print(f"Confidence Score   : {analysis.confidence_score}")
        print(f"Confidence Level   : {analysis.confidence_level}")
        print(f"Allow Answer       : {analysis.allow_answer}")
        print(f"Retrieved Chunks   : {analysis.retrieved_chunks}")
        print(f"Unique Papers      : {analysis.unique_papers}")
        print(f"Average Similarity : {analysis.average_similarity}")
        print(f"Maximum Similarity : {analysis.maximum_similarity}")
        print(f"Reason             : {analysis.reason}")
        print("=======================================\n")
        
        print("\nRetrieved Documents\n")

        for i, hit in enumerate(hits, start=1):

            print("=" * 70)

            print(i)

            print(hit["metadata"]["paper_title"])

            print(hit["distance"])

        papers = sorted(

            list(

                set(

                    h["metadata"]["paper_title"]

                    for h in hits

                )

            )

        )

        # ------------------------------------------
        # Reject if confidence is LOW
        # ------------------------------------------

        if not analysis.allow_answer:

            return {

                "answer": (
                    "I couldn't find enough supporting evidence "
                    "in the indexed literature to answer this "
                    "question reliably."
                ),

                "sources": papers,

                "confidence": analysis.confidence_score,

                "confidence_level": analysis.confidence_level,

                "reason": analysis.reason,

                "retrieved_chunks": analysis.retrieved_chunks,

                "unique_papers": analysis.unique_papers,

                "average_similarity": analysis.average_similarity,

                "maximum_similarity": analysis.maximum_similarity

            }    

        context = self.build_context(hits)

        prompt = f"""
        Evidence Confidence

        {analysis.confidence_level}

        Question

        {question}

        Retrieved Passages

        {context}

        Instructions

        Use ONLY the retrieved passages.

        If information is missing, explicitly state that.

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

        papers = sorted(
            list(
                set(
                    h["metadata"]["paper_title"]
                    for h in hits
                )
            )
        )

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

    print(result["answer"])

    print("\nSources")

    for p in result["sources"]:

        print("-", p)