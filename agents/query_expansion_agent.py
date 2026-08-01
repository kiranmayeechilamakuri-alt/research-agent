"""
Query Expansion Agent
---------------------

Expands user queries before searching.

Version 1:
Dictionary-based expansion.

Later versions:
- LLM expansion
- MeSH terms
- WordNet
- Ontology expansion
"""

from typing import List
from utils.logger import logger

class QueryExpansionAgent:

    def __init__(self):

        self.dictionary = {

            "oral cancer": [

                "oral squamous cell carcinoma",

                "OSCC",

                "mouth cancer",

                "head and neck cancer"

            ],

            "tachycardia": [

                "arrhythmia",

                "cardiac arrhythmia",

                "fast heart rate",

                "heart rhythm disorder"

            ],

            "ecg": [

                "electrocardiogram",

                "electrocardiography"

            ],

            "llm": [

                "large language model",

                "foundation model",

                "generative AI"

            ],

            "multi agent": [

                "multi-agent systems",

                "autonomous agents",

                "agentic AI"

            ]

        }

    ###########################################################

    def expand(self, query: str) -> str:

        expanded = [

            query

        ]

        q = query.lower()

        for key, synonyms in self.dictionary.items():

            if key in q:

                expanded.extend(

                    synonyms

                )

        expanded = list(

            dict.fromkeys(expanded)

        )

        final_query = " OR ".join(expanded)

        return final_query


##############################################################

if __name__ == "__main__":

    agent = QueryExpansionAgent()

    while True:

        query = input("\nEnter Query : ")

        logger.info("")

        logger.info(agent.expand(query))