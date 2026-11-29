"""Environment setup that must run before `crewai` is imported.

CrewAI reads its telemetry switches at import time, so every entry point
imports this module first:

    import bootstrap  # noqa: F401  (must come before any crewai import)
"""

import os

from dotenv import load_dotenv

# Load .env first so a value set there (e.g. CREWAI_TELEMETRY_OPT_OUT=false)
# takes precedence over the defaults below.
load_dotenv()

for _var in ("OTEL_SDK_DISABLED", "CREWAI_TELEMETRY_OPT_OUT", "CREWAI_DISABLE_TELEMETRY"):
    os.environ.setdefault(_var, "true")
