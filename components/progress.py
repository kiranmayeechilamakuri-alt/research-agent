import streamlit as st


def render_progress():

    st.subheader("⚡ Multi-Agent Pipeline")

    agents = [

        "Search Agent",

        "PDF Parser",

        "Vector Store",

        "Literature Review",

        "Cross-Paper Analysis",

        "Research Gap Detection",

        "RAG"

    ]

    for agent in agents:

        st.markdown(f"""
        <div class="status">

        🟢 <b>{agent}</b>

        <br>

        Completed

        </div>
        """, unsafe_allow_html=True)