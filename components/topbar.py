import streamlit as st


def render_topbar():
    """
    Top Research Setup section.

    Returns:
        topic (str)
        max_papers (int)
        build (bool)
    """

    st.markdown(
        """
        <div style="
            background:#ffffff;
            padding:20px;
            border-radius:14px;
            border:1px solid #E5E7EB;
            margin-bottom:20px;
            box-shadow:0 2px 8px rgba(0,0,0,0.05);
        ">
            <h3 style="margin:0;color:#1F2937;">
                🔍 Research Setup
            </h3>
            <p style="
                margin-top:6px;
                color:#6B7280;
                font-size:15px;">
                Configure your literature search and build the knowledge base.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns([6, 2, 2])

    with col1:
        topic = st.text_input(
            "Research Topic",
            placeholder="e.g. Multi-Agent Large Language Models",
            label_visibility="visible",
        )

    with col2:
        max_papers = st.selectbox(
            "Max Papers",
            [3, 5, 10, 15, 20],
            index=1,
        )

    with col3:
        st.write("")
        st.write("")
        build = st.button(
            "🚀 Build Knowledge Base",
            use_container_width=True,
            type="primary",
        )

    return topic, max_papers, build