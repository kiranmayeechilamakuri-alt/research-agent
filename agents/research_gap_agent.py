"""
Research Gap Detection Agent
----------------------------
Analyzes the Cross-Paper Reasoning report and identifies:

1. Research gaps
2. Open problems
3. Under-explored topics
4. Novel research ideas
5. Future research directions
"""

from openai import OpenAI

from config import GROQ_API_KEY, GROQ_MODEL
from utils.logger import logger

SYSTEM_PROMPT = """
You are an experienced scientific researcher.

Your task is to analyze the provided cross-paper analysis and identify
research opportunities.

Produce the report using the following sections.

# Research Gaps

Identify the important gaps in existing research.

For each gap explain

- Why it is a gap
- Why it matters
- Which papers expose this gap

---------------------------------------

# Open Problems

List unresolved scientific problems.

---------------------------------------

# Under-explored Topics

Identify topics receiving little attention.

---------------------------------------

# Novel Research Ideas

Suggest original research ideas.

Each idea should include

- Motivation
- Expected contribution

---------------------------------------

# Future Research Directions

Recommend promising future work.

IMPORTANT

Use ONLY the supplied analysis.

Do NOT invent facts.

If the analysis is insufficient,
explicitly state that.
"""


class ResearchGapAgent:

    def __init__(self):

        self.client = OpenAI(
            api_key=GROQ_API_KEY,
            base_url="https://api.groq.com/openai/v1"
        )

        self.model = GROQ_MODEL

    def analyze(self, topic: str, cross_paper_analysis: str):

        prompt = f"""
Research Topic

{topic}

---------------------------------------

Cross-Paper Analysis

{cross_paper_analysis}

---------------------------------------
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

        return response.choices[0].message.content.strip()


if __name__ == "__main__":

    sample_analysis = """
Researchers compare several multi-agent LLM architectures.

Most papers focus on communication.

Very few compare computational cost.

Most experiments use benchmark datasets.

There is little work on healthcare applications.
"""

    agent = ResearchGapAgent()

    report = agent.analyze(
        "Multi-Agent Large Language Models",
        sample_analysis
    )

    logger.info(report)