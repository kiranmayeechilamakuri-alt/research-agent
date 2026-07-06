import streamlit as st


def render_header(dark_mode = True):
    if dark_mode: 
        bg = "linear-gradient(135deg,#111827,#1E293B)" 
        border = "#374151" 
        title = "#FFFFFF" 
        subtitle = "#CBD5E1" 
        st.markdown(
        """
        <style>

        .hero{

            background:linear-gradient(135deg,#111827,#1E293B);

            padding:35px;

            border-radius:20px;

            border:1px solid #374151;

            margin-bottom:25px;

        }

        .hero h1{

            font-size:52px;

            color:white;

            margin-bottom:5px;

        }

        .hero p{

            color:#94A3B8;

            font-size:18px;

        }

        </style>

        <div class="hero">

        <h1>🤖 AI Research Assistant</h1>

        <p>
        Multi-Agent Autonomous Research Platform
        </p>

        </div>
        """,
        unsafe_allow_html=True
    )
    else: 
        bg = "linear-gradient(135deg,#FFFFFF,#F8FAFC)" 
        border = "#E5E7EB" 
        title = "#111827" 
        subtitle = "#4B5563"
        st.markdown(
        """
        <style>

        .hero{

            background:linear-gradient(135deg,#FFFFFF,#F8FAFC);

            padding:35px;

            border-radius:20px;

            border:1px solid #E5E7EB;

            margin-bottom:25px;

        }

        .hero h1{

            font-size:52px;

            color:white;

            margin-bottom:5px;

        }

        .hero p{

            color:#94A3B8;

            font-size:18px;

        }

        </style>

        <div class="hero">

        <h1>🤖 AI Research Assistant</h1>

        <p>
        Multi-Agent Autonomous Research Platform
        </p>

        </div>
        """,
        unsafe_allow_html=True
    )

    