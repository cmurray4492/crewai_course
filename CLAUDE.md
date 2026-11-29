# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

A small CrewAI research app with a Streamlit front end. A user enters a topic, a two-agent sequential crew researches it with web search (Serper) and writes a dated, sourced markdown report, which the UI renders and offers as a PDF download.

## Commands

Windows project; the virtualenv lives in `venv/` (git-ignored).

```powershell
venv\Scripts\Activate.ps1      # PowerShell; from cmd.exe run cdm.bat
pip install -r requirements.txt
streamlit run streamlit_app.py
```

There are no tests or linter config. A run of the crew costs real OpenAI and Serper credit, so for checks that don't need a real report, use `streamlit.testing.v1.AppTest` and set `st.session_state["report"]` directly instead of clicking "Run Agents".

## Configuration

- `OPENAI_API_KEY` and `SERPER_API_KEY` are required. They come from `.env` (loaded in `bootstrap.py`) and/or `.streamlit/secrets.toml`, which is optional; when both set a key, secrets.toml wins. Both files are git-ignored.
- `MODEL` overrides the LLM (default pinned in `crew.py`); `CREW_VERBOSE=false` silences the agent logs.

## Architecture

- `bootstrap.py` must be imported **before** anything imports `crewai`: it loads `.env` and sets the telemetry-off env vars, which CrewAI only reads at import time. Every entry point starts with `import bootstrap`.
- `crew.py`: `ResearchCrew` uses CrewAI's `@CrewBase` decorator pattern. Agents and tasks are defined in `config/agents.yaml` / `config/tasks.yaml` and bound by name, so the method names (`researcher`, `analyst`, `research_task`, `analysis_task`) must match the YAML keys. `{topic}` in the YAML is filled from `kickoff(inputs={"topic": ...})`. `analysis_task` gets the research through `context: [research_task]`.
- Both agents use `inject_date=True`. The YAML prompts rely on that injected date ("current date provided in your context"), so keep them in sync.
- `tools.py`: a shared `SerperDevTool`, given only to the researcher.
- `streamlit_app.py`: the UI. The finished report is stored in `st.session_state["report"]` so it survives reruns. The download button uses `on_click="ignore"` so downloading doesn't rerun the app.
- `pdf_report.py`: converts the report's markdown into a PDF (headings, lists, bold/italic, links) using fpdf2's inline `markdown=True` markup. It uses the bundled DejaVu Sans fonts in `fonts/` for Unicode, and strips emoji, which DejaVu lacks. Without the fonts it falls back to Helvetica with latin-1 transliteration.
