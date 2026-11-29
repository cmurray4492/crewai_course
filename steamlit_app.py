import os
import streamlit as st

from crew import ResearchCrew
from fpdf import FPDF
from dotenv import load_dotenv

load_dotenv()

# ---- PRE-IMPORT GUARD -----
os.environ["OTEL_SDK_DISABLED"] = "true"
os.environ["CREWAI_TELEMETRY_OPT_OUT"] = "true"
os.environ["CREWAI_DISABLE_TELEMETRY"] = "true"

# Key Mapping
for key in ["OPENAI_API_KEY", "SERPER_API_KEY"]:
    if key in st.secrets:
        os.environ[key] = st.secrets[key]


def create_pdf(text):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("helvetica", size=12)
    clean_text = text.encode("latin-1", "replace").decode("latin-1")
    pdf.multi_cell(0, 10, text=clean_text)
    return pdf.output


st.set_page_config(page_title="AI Research Pro", layout="wide")
st.title("Agentic Research Newsroom")

topic = st.text_input(
    "What is your research goal?", placeholder="e.g. 2026 AI Development"
)

if st.button("Run Agents"):
    if not topic:
        st.warning("Please enter a reseach topic.")
    elif not os.getenv("OPENAI_API_KEY") or not os.getenv("SERPER_API_KEY"):
        st.error('Missing API Keys! Check your secrets.toml or .env.')
    else:
        with st.status("Your agents are collaborating...", expanded=True) as status:
            try:
                results = ResearchCrew().crew().kickoff(inputs={"topic": topic})

# timestamp: ("5:56")
