"""
Cross Paper Reasoning Agent
---------------------------
Compares multiple scientific papers and performs higher-level reasoning.
"""

from typing import List, Dict
from openai import OpenAI

from config import GROQ_API_KEY, GROQ_MODEL
from agents.vector_store import VectorStore
from utils.logger import logger

SYSTEM_PROMPT = """
You are an expert scientific researcher.

Your job is NOT to summarize papers individually.

Instead, compare all retrieved papers and perform cross-paper reasoning.

Generate the following sections:

# Overview

Brief description of the research field.

# Agreements

Which findings appear consistently across papers?

# Disagreements

Where do the papers disagree?

# Method Comparison

Compare

• Architectures

• Algorithms

• Training strategies

• Datasets

• Evaluation metrics

# Strengths

What are the strongest ideas introduced?

# Weaknesses

What limitations are common?

# Evolution of Research

Describe how the research evolved over time.

# Most Promising Direction

Which approach appears most promising?

Explain why.

# Open Challenges

List unresolved research challenges.

IMPORTANT

Use ONLY the supplied context.

Never invent information.

Every statement must cite the corresponding paper title.
"""


class CrossPaperReasoningAgent:

    def __init__(self, vector_store=None):

        self.store = vector_store or VectorStore()

        self.client = OpenAI(
            api_key=GROQ_API_KEY,
            base_url="https://api.groq.com/openai/v1"
        )

        self.model = GROQ_MODEL

    def retrieve(self, topic: str, k: int = 15):

        return self.store.query(
            topic,
            n_results=k
        )

    def build_context(self, hits: List[Dict]):

        context = []

        for h in hits:

            title = h["metadata"].get("paper_title", "Unknown")
            page = h["metadata"].get("page", "?")

            context.append(
                f"""
Paper Title: {title}

Page: {page}

{h["text"]}
"""
            )

        return "\n\n=============================\n\n".join(context)

    def analyze(self, topic: str, k: int = 15):

        hits = self.retrieve(topic, k)

        if len(hits) == 0:

            return {
                "analysis": "No indexed papers found.",
                "sources": []
            }

        context = self.build_context(hits)

        prompt = f"""

Research Topic

{topic}


Retrieved Papers

{context}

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

            "analysis": text,

            "sources": papers

        }


if __name__ == "__main__":

    topic = "Multi-Agent Large Language Models"

    agent = CrossPaperReasoningAgent()

    result = agent.analyze(topic)

    logger.info("=" * 80)

    logger.info(result["analysis"])

    logger.info("\n\nPAPERS USED\n")

    for paper in result["sources"]:

        logger.info("-", paper)