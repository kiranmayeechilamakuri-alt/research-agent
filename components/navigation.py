import streamlit as st


def render_navigation():

    with st.container():

        st.markdown(
            """
            <style>

            .nav-card{

                background:#111827;
                padding:25px;
                border-radius:18px;
                border:1px solid #1F2937;

                position:sticky;
                top:20px;

            }

            .nav-title{

                font-size:28px;
                font-weight:bold;
                color:white;
                margin-top:10px;
                margin-bottom:0px;

            }

            .nav-sub{

                color:#94A3B8;
                font-size:14px;
                margin-bottom:30px;

            }

            .nav-item{

                background:#1E293B;

                padding:14px;

                border-radius:10px;

                margin-bottom:10px;

                color:white;

                font-size:17px;

            }

            </style>
            """,
            unsafe_allow_html=True
        )

        st.markdown(
            """
            <div class="nav-card">

            <center>

            <img src="https://cdn-icons-png.flaticon.com/512/4712/4712027.png"
                 width="90">

            <p class="nav-title">

            AI Research Assistant

            </p>

            <p class="nav-sub">

            Multi-Agent Autonomous Research Platform

            </p>

            </center>

            <div class="nav-item">🏠 Dashboard</div>

            <div class="nav-item">📚 Build Knowledge Base</div>

            <div class="nav-item">💬 Chat</div>

            <div class="nav-item">📄 Literature Review</div>

            <div class="nav-item">🧠 Cross-Paper Analysis</div>

            <div class="nav-item">💡 Research Gaps</div>

            <div class="nav-item">📝 Research Paper</div>

            <div class="nav-item">📤 Export</div>

            </div>
            """,
            unsafe_allow_html=True
        )