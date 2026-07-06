import streamlit as st


def render_status():

    st.subheader("⚡ Agent Status")

    status = st.session_state.get("agent_status", {})

    colors = {

        "Waiting": "⚪",

        "Running": "🟡",

        "Completed": "🟢",

        "Ready": "🔵",

        "Failed": "🔴"

    }

    for agent, state in status.items():

        icon = colors.get(state, "⚪")

        st.markdown(
            f"""
<div style="
padding:12px;
margin-bottom:10px;
border-radius:10px;
border:1px solid #334155;
background:#1E293B;
">

<b>{icon} {agent}</b><br>

<small>{state}</small>

</div>
""",
            unsafe_allow_html=True
        )