import streamlit as st


def render_sidebar():

    # -----------------------------
    # Logo
    # -----------------------------
    st.sidebar.image(
        "assets/robot.png",
        width=120,
    )

    st.sidebar.markdown(
        "<h2 style='text-align:center;'>AI Research Assistant</h2>",
        unsafe_allow_html=True
    )

    st.sidebar.caption(
        "Multi-Agent Autonomous Research Assistant"
    )

    st.sidebar.divider()

    # -----------------------------
    # Theme Toggle
    # -----------------------------
    dark_mode = st.sidebar.toggle(
        "🌙 Dark Mode",
        value=True
    )

    st.sidebar.divider()

    # -----------------------------
    # Research Setup
    # -----------------------------
    st.sidebar.subheader("📚 Research Setup")

    topic = st.sidebar.text_input(
        "Research Topic",
        placeholder="Multi-Agent Large Language Models"
    )

    max_papers = st.sidebar.slider(
        "Maximum Papers",
        min_value=3,
        max_value=20,
        value=5
    )

    build = st.sidebar.button(
        "🚀 Build Knowledge Base",
        use_container_width=True
    )

    st.sidebar.divider()

    # -----------------------------
    # Technologies
    # -----------------------------
    st.sidebar.subheader("🛠 Technologies")

    st.sidebar.write("🧠 Gemini")
    st.sidebar.write("🔗 LangGraph")
    st.sidebar.write("📄 arXiv")
    st.sidebar.write("📚 ChromaDB")
    st.sidebar.write("📑 PyMuPDF")

    return topic, max_papers, build, dark_mode