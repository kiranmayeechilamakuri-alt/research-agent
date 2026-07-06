import streamlit as st
from services.research_service import ResearchService
import inspect
import agents.literature_review_agent as lra
from components.theme import load_dark_theme, load_light_theme
from components.sidebar import render_sidebar
from components.chat import render_chat
from components.tabs import render_tabs
from components.status import render_status
from components.header import render_header
from components.dashboard import render_dashboard_cards
# from components.navigation import render_navigation

# ==========================================================
# PAGE CONFIG
# ==========================================================

st.set_page_config(
    page_title="AI Research Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================================
# SIDEBAR
# ==========================================================

topic, max_papers, build, dark_mode = render_sidebar()

# ==========================================================
# THEME
# ==========================================================
# dark_mode = st.toggle("🌙 Dark Mode", value=True)
if dark_mode:
    load_dark_theme()
else:
    load_light_theme()

# ==========================================================
# SESSION STATE
# ==========================================================

if "service" not in st.session_state:
    st.session_state.service = ResearchService()

if "result" not in st.session_state:
    st.session_state.result = None

if "agent_status" not in st.session_state:

    st.session_state.agent_status = {

        "Search Agent": "Waiting",

        "PDF Parser": "Waiting",

        "Vector Store": "Waiting",

        "Literature Review": "Waiting",

        "Cross-Paper": "Waiting",

        "Research Gap": "Waiting",

        "RAG": "Waiting"

    }
# ==========================================================
# BUILD KNOWLEDGE BASE
# ==========================================================

if build:

    if topic.strip() == "":
        st.warning("Please enter a research topic.")
        st.stop()

    with st.spinner("🚀 Building Research Knowledge Base..."):

        result = st.session_state.service.build_knowledge_base(
            topic,
            max_papers
        )

        st.session_state.result = result

# ==========================================================
# HEADER
# ==========================================================

render_header(dark_mode)

# ==========================================================
# DASHBOARD
# ==========================================================

if st.session_state.result is not None:

    render_dashboard_cards(
        st.session_state.result
    )

    st.divider()

# ==========================================================
# MAIN WORKSPACE
# ==========================================================

# left, right = st.columns([4, 1])
workspace, status = st.columns([4,1])
# with nav:

#     render_navigation()

with workspace:

    render_chat(
        st.session_state.service
    )

with status:

    render_status()

# ==========================================================
# RESULTS
# ==========================================================

if st.session_state.result is not None:

    st.divider()

    render_tabs(
        st.session_state.result
    )