from crewai import Agent, Crew, Task, Process, LLM
from crewai.project import CrewBase, agent, crew, task
from retention_intelligence_flow.tools.customer_tools import (
    FetchCustomerDataTool,
    FetchAccountDetailTool,
    FetchSupportTicketThemesTool,
)

CLAUDE_LLM = LLM(
    model="anthropic/claude-sonnet-4-20250514",
    temperature=0.3,
    max_tokens=4096,
)

@CrewBase
class RetentionCrew():
    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def risk_analyst(self) -> Agent:
        return Agent(
            config=self.agents_config["risk_analyst"],
            tools=[FetchCustomerDataTool()],
            llm=CLAUDE_LLM,
        )

    @agent
    def root_cause_investigator(self) -> Agent:
        return Agent(
            config=self.agents_config["root_cause_investigator"],
            tools=[FetchAccountDetailTool(), FetchSupportTicketThemesTool()],
            llm=CLAUDE_LLM,
        )

    @agent
    def outreach_strategist(self) -> Agent:
        return Agent(
            config=self.agents_config["outreach_strategist"],
            tools=[],
            llm=CLAUDE_LLM,
        )

    @task
    def score_accounts(self) -> Task:
        return Task(config=self.tasks_config["score_accounts"])

    @task
    def investigate_risks(self) -> Task:
        return Task(config=self.tasks_config["investigate_risks"])

    @task
    def create_playbooks(self) -> Task:
        return Task(config=self.tasks_config["create_playbooks"])

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
