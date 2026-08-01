"""
Domain Detection Agent
----------------------
Detects the research domain from the user's query.

This information is later used by:
- Search Strategy
- Re-ranking
- PDF Download Strategy
"""

from dataclasses import dataclass
from utils.logger import logger

@dataclass
class DomainResult:

    domain: str

    confidence: float


class DomainDetectionAgent:

    def __init__(self):

        self.rules = {

            "Biomedical": [

                "cancer",
                "tumor",
                "disease",
                "gene",
                "protein",
                "drug",
                "clinical",
                "medical",
                "medicine",
                "covid",
                "heart",
                "ecg",
                "tachycardia",
                "diabetes",
                "patient",
                "hospital",
                "oral",
            ],

            "Computer Vision": [

                "image",
                "vision",
                "segmentation",
                "detection",
                "classification",
                "dehazing",
                "deraining",
                "fog",
                "super resolution",
                "gan",
                "cnn",
                "transformer",
            ],

            "IoT": [

                "iot",
                "sensor",
                "edge",
                "mqtt",
                "wireless",
                "embedded",
                "raspberry",
                "arduino",
            ],

            "Blockchain": [

                "blockchain",
                "bitcoin",
                "ethereum",
                "smart contract",
                "web3",
            ],

            "Cyber Security": [

                "malware",
                "intrusion",
                "phishing",
                "cyber",
                "encryption",
            ],

            "NLP": [

                "llm",
                "language model",
                "bert",
                "gpt",
                "rag",
                "nlp",
            ],
        }

    ##########################################################

    def detect(self, query: str) -> DomainResult:

        q = query.lower()

        scores = {}

        for domain, words in self.rules.items():

            score = 0

            for word in words:

                if word in q:

                    score += 1

            scores[domain] = score

        best = max(scores, key=scores.get)

        confidence = scores[best] / max(1, len(self.rules[best]))

        if scores[best] == 0:

            best = "General"

            confidence = 0.0

        return DomainResult(

            domain=best,

            confidence=round(confidence, 2)

        )


############################################################

if __name__ == "__main__":

    agent = DomainDetectionAgent()

    queries = [

        "oral cancer",

        "image dehazing",

        "iot security",

        "blockchain consensus",

        "large language models"

    ]

    for q in queries:

        result = agent.detect(q)

        logger.info(q)

        logger.info(result)

        logger.info("")