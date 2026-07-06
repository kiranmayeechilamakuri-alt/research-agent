import streamlit as st


def render_chat(service):

    if "messages" not in st.session_state:

        st.session_state.messages = []

    for msg in st.session_state.messages:

        with st.chat_message(msg["role"]):

            st.markdown(msg["content"])

    question = st.chat_input(
        "Ask a question..."
    )

    if question:

        st.session_state.messages.append(
            {
                "role": "user",
                "content": question
            }
        )

        with st.chat_message("user"):

            st.markdown(question)

        answer = service.ask_question(question)

        with st.chat_message("assistant"):

            st.markdown(answer["answer"])

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": answer["answer"]
            }
        )