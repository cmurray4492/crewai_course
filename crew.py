import bootstrap  # noqa: F401  (must come before any crewai import)

import os

from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from tools import search_tool

# Pinned so a CrewAI upgrade can't silently change the model (and the cost).
# Override with MODEL in .env.
LLM_MODEL = os.getenv("MODEL", "gpt-6-luna")

# Set CREW_VERBOSE=false to quieten the per-step agent logs in the terminal.
VERBOSE = os.getenv("CREW_VERBOSE", "true").lower() not in ("0", "false", "no")

DATE_FORMAT = "%B %d, %Y"


@CrewBase
class ResearchCrew:
    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def researcher(self) -> Agent:
        return Agent(
            config=self.agents_config["researcher"],  # type: ignore[index]
            tools=[search_tool],
            llm=LLM_MODEL,
            verbose=VERBOSE,
            inject_date=True,
            date_format=DATE_FORMAT,
            # Stop a runaway search loop from burning Serper/OpenAI credit.
            max_iter=15,
            max_execution_time=300,
        )

    @agent
    def analyst(self) -> Agent:
        return Agent(
            config=self.agents_config["analyst"],  # type: ignore[index]
            llm=LLM_MODEL,
            verbose=VERBOSE,
            inject_date=True,
            date_format=DATE_FORMAT,
            max_iter=10,
            max_execution_time=300,
        )

    @task
    def research_task(self) -> Task:
        return Task(config=self.tasks_config["research_task"])  # type: ignore[index]

    @task
    def analysis_task(self) -> Task:
        return Task(config=self.tasks_config["analysis_task"])  # type: ignore[index]

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=VERBOSE,
        )
