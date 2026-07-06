import streamlit as st
from utils.citation_generator import CitationGenerator


def render_tabs(result):

    section = st.segmented_control(
        "📑 Sections",
        [
            "📚 Literature Review",
            "🧠 Cross-Paper Analysis",
            "💡 Research Gaps",
            "📖 References",
        ],
        default="📚 Literature Review",
        key="active_section"
    )

    if section == "📚 Literature Review":
        st.subheader("📚 Literature Review")
        st.markdown(
            result.get(
                "literature_review",
                "No literature review available."
            )
        )

    elif section == "🧠 Cross-Paper Analysis":
        st.subheader("🧠 Cross-Paper Analysis")
        st.markdown(
            result.get(
                "cross_paper_analysis",
                "No cross-paper analysis available."
            )
        )

    elif section == "💡 Research Gaps":
        st.subheader("💡 Research Gaps")
        st.markdown(
            result.get(
                "research_gaps",
                "No research gaps detected."
            )
        )

    elif section == "📖 References":
        st.subheader("📖 Research References")
        style = st.selectbox(
            "Citation Style",
            ["IEEE", "APA", "MLA", "BibTeX"],
            key="citation_style"
        )

        papers = result.get("papers", [])

        if not papers:
            st.info("No papers available.")

        else:
            references = CitationGenerator.generate(
                papers,
                style
            )

            for ref in references:
                st.markdown(ref)
                st.markdown("---")

            st.download_button(
                "⬇ Download References",
                "\n\n".join(references),
                file_name=f"references_{style.lower()}.txt",
                mime="text/plain"
            )






    # =====================================================
    # Literature Review
    # =====================================================

    # with tab1:

    #     st.subheader("📚 Literature Review")

    #     st.markdown(
    #         result.get(
    #             "literature_review",
    #             "No literature review available."
    #         )
    #     )

    # =====================================================
    # Cross Paper Analysis
    # =====================================================

    # with tab2:

    #     st.subheader("🧠 Cross-Paper Analysis")

    #     st.markdown(
    #         result.get(
    #             "cross_paper_analysis",
    #             "No cross-paper analysis available."
    #         )
    #     )

    # =====================================================
    # Research Gaps
    # =====================================================

    # with tab3:

    #     st.subheader("💡 Research Gaps")

    #     st.markdown(
    #         result.get(
    #             "research_gaps",
    #             "No research gaps detected."
    #         )
    #     )

    # =====================================================
    # References
    # =====================================================

    # with tab4:

    #     st.subheader("📖 Research References")

    #     style = st.selectbox(
    #         "Citation Style",
    #         ["IEEE", "APA", "MLA", "BibTeX"],
    #         key="citation_style"
    #     )

    #     papers = result.get("papers", [])

    #     if not papers:

    #         st.info("No papers available.")

    #     else:

    #         references = CitationGenerator.generate(
    #             papers,
    #             style
    #         )

    #         for ref in references:

    #             st.markdown(ref)
    #             st.markdown("---")

    #         st.download_button(
    #             "⬇ Download References",
    #             "\n\n".join(references),
    #             file_name=f"references_{style.lower()}.txt",
    #             mime="text/plain"
    #         )