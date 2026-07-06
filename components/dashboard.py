import streamlit as st


def render_dashboard_cards(result):

    papers = len(result.get("papers", []))

    chunks = result.get("total_chunks", 0)

    gaps = len(result.get("research_gaps", "").split("\n"))

    sources = len(result.get("review_sources", []))

    st.markdown("""

    <style>

    .card{

        background:#1E293B;

        padding:25px;

        border-radius:18px;

        text-align:center;

        border:1px solid #334155;

    }

    .card h1{

        color:#60A5FA;

        margin:0;

    }

    .card p{

        color:#CBD5E1;

    }

    </style>

    """, unsafe_allow_html=True)

    c1,c2,c3,c4=st.columns(4)

    with c1:

        st.markdown(f"""

        <div class="card">

        <h1>{papers}</h1>

        <p>Papers</p>

        </div>

        """,unsafe_allow_html=True)

    with c2:

        st.markdown(f"""

        <div class="card">

        <h1>{chunks}</h1>

        <p>Chunks</p>

        </div>

        """,unsafe_allow_html=True)

    with c3:

        st.markdown(f"""

        <div class="card">

        <h1>{sources}</h1>

        <p>Sources</p>

        </div>

        """,unsafe_allow_html=True)

    with c4:

        st.markdown(f"""

        <div class="card">

        <h1>{gaps}</h1>

        <p>Research Gaps</p>

        </div>

        """,unsafe_allow_html=True)