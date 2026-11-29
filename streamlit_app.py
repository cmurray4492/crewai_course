import bootstrap  # noqa: F401  (must come before any crewai import)

import logging
import os

import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError

from crew import ResearchCrew
from pdf_report import markdown_to_pdf

REQUIRED_KEYS = ("OPENAI_API_KEY", "SERPER_API_KEY")

logger = logging.getLogger(__name__)


def load_secrets_into_env() -> None:
    """Copy API keys from .streamlit/secrets.toml over any .env values.

    The secrets file is optional: without it, keys come from .env alone.
    """
    try:
        for key in REQUIRED_KEYS:
            if key in st.secrets:
                os.environ[key] = st.secrets[key]
    except StreamlitSecretNotFoundError:
        pass


@st.cache_data(max_entries=20)
def build_pdf(report: str) -> bytes:
    return markdown_to_pdf(report)


st.set_page_config(page_title="AI Research Pro", layout="wide")
load_secrets_into_env()
st.session_state.setdefault("report", None)

st.title("🤖 Agentic Research Newsroom")

topic = st.text_input(
    "What is your research goal?", placeholder="e.g., 2026 AI developments"
)

if st.button("Run Agents"):
    missing = [key for key in REQUIRED_KEYS if not os.getenv(key)]
    if not topic.strip():
        st.warning("Please enter a research topic.")
    elif missing:
        st.error(
            f"Missing API keys: {', '.join(missing)}. "
            "Add them to .streamlit/secrets.toml or .env."
        )
    else:
        with st.status("🛠️ Agents are collaborating...", expanded=True) as status:
            try:
                result = ResearchCrew().crew().kickoff(inputs={"topic": topic.strip()})
            except Exception as e:
                logger.exception("Crew run failed for topic %r", topic)
                status.update(label="❌ The agents hit an error", state="error", expanded=True)
                st.exception(e)
            else:
                # Kept in session state so the report survives later reruns,
                # e.g. when the user changes the topic text.
                st.session_state.report = str(result.raw)
                status.update(label="✅ Success!", state="complete", expanded=False)

if report := st.session_state.report:
    st.subheader("Final Report")
    st.markdown(report)
    st.download_button(
        label="📥 Download PDF",
        data=build_pdf(report),
        file_name="research_report.pdf",
        mime="application/pdf",
        on_click="ignore",  # download without rerunning the app
    )
