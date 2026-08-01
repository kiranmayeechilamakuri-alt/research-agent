"""
Literature Review Agent
-----------------------
Generates a structured literature review from the indexed scientific papers.

Workflow:
1. Retrieve the most relevant chunks from the Vector Store.
2. Build a context containing paper excerpts.
3. Ask Gemini to synthesize a structured literature review.
4. Return the review along with the papers used.
"""

from typing import List, Dict
# from google import genai
from openai import OpenAI
from config import GROQ_API_KEY, GROQ_MODEL

# from config import GEMINI_API_KEY, GEMINI_MODEL
from agents.vector_store import VectorStore
from utils.logger import logger

SYSTEM_PROMPT = """
You are an expert scientific literature reviewer.

Your task is to generate a high-quality literature review using ONLY
the retrieved passages.

Follow this structure:

1. Introduction
   - Briefly introduce the research area.

2. Paper-wise Summary
   For each paper:
      • Paper Title
      • Main Contribution
      • Methodology
      • Strengths
      • Limitations

3. Comparative Analysis
   Compare the papers based on:
      • Methods
      • Performance
      • Advantages
      • Disadvantages

4. Research Trends
   Identify emerging trends.

5. Challenges
   Mention the major challenges discussed.

6. Future Research Directions
   Suggest possible future work.

Important Rules:
- Use ONLY the provided context.
- Do NOT invent facts.
- Cite every statement using the paper title in brackets.
- If information is unavailable, explicitly state that.
"""


class LiteratureReviewAgent:

    def __init__(self, vector_store: VectorStore = None):
        self.store = vector_store or VectorStore()
        # self.client = genai.Client(api_key=GEMINI_API_KEY)
        self.client = OpenAI(

        api_key=GROQ_API_KEY,

        base_url="https://api.groq.com/openai/v1"

        )
        self.model = GROQ_MODEL
    
    def retrieve(self, topic: str, k: int = 12) -> List[Dict]:
        return self.store.query(topic, n_results=k)

    def build_context(self, hits: List[Dict]) -> str:

        context = []

        for h in hits:

            title = h["metadata"].get("paper_title", "Unknown Paper")
            page = h["metadata"].get("page", "?")

            context.append(
                f"""
Paper Title: {title}
Page: {page}

{h['text']}
"""
            )

        return "\n\n-------------------------\n\n".join(context)

    def generate_review(self, topic: str, k: int = 12):
        
        hits = self.retrieve(topic, k)

        if len(hits) == 0:
            return {
                "review": "No indexed papers available.",
                "sources": []
            }

        context = self.build_context(hits)

        prompt = f"""
Research Topic:

{topic}

Retrieved Literature:

{context}
"""

        logger.info("USING GROQ LITERATURE REVIEW")
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
        {
            "role": "user",
            "content": SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": prompt
        }
    ],
    temperature=0.2
)

        text = response.choices[0].message.content.strip()

        papers = sorted(
            list(
                set(
                    h["metadata"]["paper_title"]
                    for h in hits
                )
            )
        )

        return {
            "review": text,
            "sources": papers
        }


if __name__ == "__main__":

    topic = "Multi-Agent Large Language Models"

    agent = LiteratureReviewAgent()

    result = agent.generate_review(topic)

    logger.info("=" * 80)
    logger.info(result["review"])

    logger.info("\n\nPAPERS USED\n")

    for p in result["sources"]:
        logger.info("-", p)