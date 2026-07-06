import streamlit as st


def render_metrics(result):

    papers = len(result.get("papers", []))
    chunks = result.get("total_chunks", 0)

    agents = 7

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "📄 Papers",
        papers
    )

    col2.metric(
        "📚 Chunks",
        chunks
    )

    col3.metric(
        "🤖 Agents",
        agents
    )

    col4.metric(
        "✅ Status",
        "Ready"
    )