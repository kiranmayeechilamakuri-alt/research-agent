"""
CLI entry point.

Usage:
    python main.py "your research topic" "your specific question" [max_papers]

Example:
    python main.py "retrieval augmented generation for scientific literature" \\
                    "How do RAG systems handle multi-document reasoning?" 4
"""
import sys
import json
import time

from fastapi.responses import StreamingResponse

from utils.status_manager import status_queue
from coordinator import build_graph, ResearchState


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)

    topic = sys.argv[1]
    question = sys.argv[2]
    max_papers = int(sys.argv[3]) if len(sys.argv) > 3 else 3

    app = build_graph()
    state: ResearchState = {
        "topic": topic,
        "question": question,
        "max_papers": max_papers,
        "papers": [],
        "total_chunks": 0,
        "literature_review": "",
        "review_sources": [],
        "cross_paper_analysis": "",
        "cross_paper_sources": [],
        "research_gaps": "",
        "answer": "",
        "sources": [],
        "log": [],
    }

    print(f"Running pipeline for topic: '{topic}'\n")
    final_state = app.invoke(state)

    print("\n".join(final_state["log"]))
    print("\n" + "=" * 80)
    print("LITERATURE REVIEW")
    print("=" * 80)
    print(final_state["literature_review"])
    print("ANSWER")
    print("=" * 80)
    print("\n" + "=" * 80)
    print("CROSS-PAPER REASONING")
    print("=" * 80)
    print(final_state["cross_paper_analysis"])
    print("\n" + "=" * 80)
    print("RESEARCH GAP ANALYSIS")
    print("=" * 80)
    print(final_state["research_gaps"])
    print(final_state["answer"])
    print("\nSOURCES:")
    for s in final_state["sources"]:
        print(f"  - {s}")
        
def event_stream():
    while True:
        if not status_queue.empty():
            data = status_queue.get()
            yield f"data: {json.dumps(data)}\n\n"
        time.sleep(0.2)

if __name__ == "__main__":
    main()
