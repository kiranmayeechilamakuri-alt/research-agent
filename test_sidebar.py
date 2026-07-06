import streamlit as st

st.set_page_config(
    page_title="Test",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.sidebar.title("Sidebar Test")
st.sidebar.write("If you can see this, Streamlit is fine.")

st.title("Main Window")