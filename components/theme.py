import streamlit as st


# ============================================================
# COMMON CSS
# ============================================================

COMMON_CSS = """
/* -----------------------------
   Remove Streamlit Header
----------------------------- */

header {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

#MainMenu {
    visibility: hidden;
}

/* -----------------------------
   Remove Top White Space
----------------------------- */

.block-container {
    padding-top: 0.6rem !important;
    padding-bottom: 1rem !important;
    padding-left: 2rem !important;
    padding-right: 2rem !important;
}

/* -----------------------------
   Sidebar Width
----------------------------- */

[data-testid="stSidebar"] {
    width: 320px !important;
}

/* -----------------------------
   Buttons
----------------------------- */

.stButton > button {
    width: 100%;
    height: 48px;
    border-radius: 12px;
    font-weight: 600;
    font-size: 16px;
    transition: 0.3s;
}

/* -----------------------------
   Inputs
----------------------------- */

.stTextInput input,
.stTextArea textarea {
    border-radius: 12px !important;
    padding: 12px !important;
}

/* -----------------------------
   Slider
----------------------------- */

.stSlider {
    padding-top: 10px;
}

/* -----------------------------
   Chat
----------------------------- */

.stChatMessage {
    border-radius: 12px;
    padding: 12px;
    margin-bottom: 10px;
}

/* -----------------------------
   Cards
----------------------------- */

.metric-card {
    border-radius: 15px;
    padding: 20px;
    margin-bottom: 15px;
}

/* -----------------------------
   Hide Extra Space
----------------------------- */

section.main > div {
    padding-top: 0rem !important;
}
"""


# ============================================================
# DARK THEME
# ============================================================

def load_dark_theme():

    st.markdown(
        f"""
<style>

{COMMON_CSS}

/* Background */

.stApp {{
    background-color: #0F172A;
}}

.main {{
    background-color: #0F172A;
}}

/* Sidebar */

[data-testid="stSidebar"] {{
    background-color: #111827;
    border-right: 1px solid #1F2937;
}}

[data-testid="stSidebar"] * {{
    color: white;
}}

/* Headings */

h1,h2,h3,h4,h5,h6 {{
    color: white;
}}

/* Paragraphs */

p,label,span {{
    color: #CBD5E1;
}}

/* Inputs */

.stTextInput input,
.stTextArea textarea {{

    background: #1E293B !important;
    color: white !important;
    border: 1px solid #334155 !important;
}}

/* Buttons */

.stButton > button {{

    background: linear-gradient(90deg,#2563EB,#3B82F6);
    color: white;
    border: none;
}}

.stButton > button:hover {{

    background: linear-gradient(90deg,#1D4ED8,#2563EB);
}}

/* Chat */

.stChatMessage {{

    background: #1E293B;
}}

/* Metric Cards */

.metric-card {{

    background: #1E293B;
    box-shadow: 0px 4px 15px rgba(0,0,0,0.35);
}}

hr {{
    border-color: #334155;
}}

/* Header */

.hero {{

    background: linear-gradient(135deg,#FFFFFF,#EEEEEE);
}}


</style>
""",
        unsafe_allow_html=True,
    )


# ============================================================
# LIGHT THEME
# ============================================================

def load_light_theme():

    st.markdown(
        f"""
<style>

{COMMON_CSS}

/* Background */

.stApp {{
    background-color: #F8FAFC;
}}

.main {{
    background-color: #F8FAFC;
}}

/* Sidebar */

[data-testid="stSidebar"] {{
    background-color: white;
    border-right: 1px solid #E5E7EB;
}}

[data-testid="stSidebar"] * {{
    color: #111827;
}}

/* Headings */

h1,h2,h3,h4,h5,h6 {{
    color: #111827;
}}

/* Paragraphs */

p,label,span {{
    color: #374151;
}}

/* Inputs */

.stTextInput input,
.stTextArea textarea {{

    background: white !important;
    color: #111827 !important;
    border: 1px solid #D1D5DB !important;
}}

/* Buttons */

.stButton > button {{

    background: linear-gradient(90deg,#2563EB,#3B82F6);
    color: white;
    border: none;
}}

.stButton > button:hover {{

    background: linear-gradient(90deg,#1D4ED8,#2563EB);
}}

/* Chat */

.stChatMessage {{

    background: white;
    border: 1px solid #E5E7EB;
}}

/* Metric Cards */

.metric-card {{

    background: white;
    border: 1px solid #E5E7EB;
    box-shadow: 0px 4px 15px rgba(0,0,0,0.08);
}}

hr {{
    border-color: #E5E7EB;
}}

</style>
""",
        unsafe_allow_html=True,
    )