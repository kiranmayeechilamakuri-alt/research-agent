from dataclasses import dataclass


@dataclass
class QueryIntent:
    intent: str
    retrieval_k: int
    max_chunks_per_paper: int


class IntentDetectionAgent:

    def detect(self, question: str) -> QueryIntent:

        q = question.lower()

        #########################################################
        # Metadata Questions
        #########################################################

        metadata_keywords = [
            "how many",
            "count",
            "list",
            "paper names",
            "titles",
            "authors",
            "journal",
            "published",
            "year",
            "doi",
            "source"
        ]

        #########################################################
        # Comparison
        #########################################################

        comparison_keywords = [
            "compare",
            "comparison",
            "difference",
            "differences",
            "versus",
            "vs",
            "better",
            "advantages",
            "disadvantages",
            "methods",
            "approaches"
        ]

        #########################################################
        # Summary
        #########################################################

        summary_keywords = [
            "summary",
            "summarize",
            "overview",
            "review",
            "survey",
            "all papers"
        ]

        #########################################################
        # Research Gap
        #########################################################

        gap_keywords = [
            "research gap",
            "future work",
            "limitations",
            "open problems",
            "research opportunities"
        ]

        #########################################################
        # Decide intent
        #########################################################

        if any(k in q for k in metadata_keywords):

            return QueryIntent(
                intent="metadata",
                retrieval_k=60,
                max_chunks_per_paper=1
            )

        if any(k in q for k in comparison_keywords):

            return QueryIntent(
                intent="comparison",
                retrieval_k=60,
                max_chunks_per_paper=2
            )

        if any(k in q for k in summary_keywords):

            return QueryIntent(
                intent="summary",
                retrieval_k=60,
                max_chunks_per_paper=1
            )

        if any(k in q for k in gap_keywords):

            return QueryIntent(
                intent="research_gap",
                retrieval_k=80,
                max_chunks_per_paper=2
            )

        #########################################################
        # Default
        #########################################################

        return QueryIntent(
            intent="qa",
            retrieval_k=20,
            max_chunks_per_paper=2
        )