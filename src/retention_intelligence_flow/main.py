#!/usr/bin/env python
from datetime import datetime, timedelta
from pydantic import BaseModel, Field
from typing import Optional

from crewai.flow import Flow, listen, router, start
from retention_intelligence_flow.crews.retention_crew.retention_crew import RetentionCrew
from retention_intelligence_flow.mock_data.customers import CUSTOMER_ACCOUNTS


class RetentionFlowState(BaseModel):
    run_date: str = Field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d"))
    renewal_window_days: int = 120
    risk_threshold: int = 60
    accounts_fetched: int = 0
    data_validated: bool = False
    validation_issues: list[str] = Field(default_factory=list)
    crew_output: Optional[str] = None
    critical_accounts: int = 0
    high_risk_accounts: int = 0


class RetentionIntelligenceFlow(Flow[RetentionFlowState]):

    @start()
    def fetch_data(self):
        print("\n" + "=" * 70)
        print("STEP 1: FETCHING CUSTOMER DATA")
        print("=" * 70)
        today = datetime.now()
        window_end = today + timedelta(days=self.state.renewal_window_days)
        eligible = []
        for account in CUSTOMER_ACCOUNTS:
            renewal = datetime.strptime(account["renewal_date"], "%Y-%m-%d")
            if renewal <= window_end:
                account["days_to_renewal"] = max((renewal - today).days, 0)
                eligible.append(account)
        self.state.accounts_fetched = len(eligible)
        print(f"  Found {len(eligible)} accounts renewing within {self.state.renewal_window_days} days")
        for acc in eligible:
            print(f"    - {acc['company_name']} (${acc['arr']:,.0f} ARR, {acc['days_to_renewal']}d to renewal)")
        return eligible

    @listen(fetch_data)
    def validate_data(self, accounts):
        print("\n" + "=" * 70)
        print("STEP 2: VALIDATING DATA QUALITY")
        print("=" * 70)
        issues = []
        for account in accounts:
            if not account.get("csm_assigned"):
                issues.append(f"{account['account_id']}: No CSM assigned")
        self.state.data_validated = len(issues) == 0
        self.state.validation_issues = issues
        if issues:
            print(f"  Warning: {len(issues)} issues found")
        else:
            print("  All data passed validation")
        return {"accounts": accounts, "quality": "good" if not issues else "acceptable"}

    @router(validate_data)
    def route_on_quality(self, validation_result):
        quality = validation_result.get("quality", "acceptable")
        if quality in ("good", "acceptable"):
            print(f"\n  Data quality: {quality.upper()} - proceeding to AI analysis")
            return "run_analysis"
        else:
            print(f"\n  Data quality: POOR - flagging for manual review")
            return "flag_for_review"

    @listen("run_analysis")
    def run_retention_crew(self):
        print("\n" + "=" * 70)
        print("STEP 4: RUNNING RETENTION INTELLIGENCE CREW")
        print("=" * 70)
        print("  Agents: Risk Analyst -> Root Cause Investigator -> Outreach Strategist")
        print("  LLM: Claude Sonnet 4")
        print("  Starting crew execution...\n")
        result = RetentionCrew().crew().kickoff()
        self.state.crew_output = str(result)
        print("\n  Crew execution complete")
        return result

    @listen("flag_for_review")
    def flag_for_review(self):
        print("\n" + "=" * 70)
        print("STEP 4b: FLAGGED FOR MANUAL REVIEW")
        print("=" * 70)
        print(f"  Issues: {len(self.state.validation_issues)}")
        return "Manual review required"

    @listen(run_retention_crew)
    def route_actions(self, crew_result):
        print("\n" + "=" * 70)
        print("STEP 5: ROUTING ACTIONS")
        print("=" * 70)
        output = str(crew_result).upper()
        self.state.critical_accounts = min(output.count("CRITICAL"), self.state.accounts_fetched)
        self.state.high_risk_accounts = min(output.count('"HIGH"'), self.state.accounts_fetched)
        print(f"  CRITICAL accounts: {self.state.critical_accounts}")
        print(f"  HIGH risk accounts: {self.state.high_risk_accounts}")
        print("  [Production: Salesforce tasks + Slack alerts created]")
        return crew_result

    @listen(route_actions)
    def generate_summary(self, _):
        print("\n" + "=" * 70)
        print("STEP 6: EXECUTIVE SUMMARY")
        print("=" * 70)
        print(f"""
  Run Date:            {self.state.run_date}
  Accounts Analysed:   {self.state.accounts_fetched}
  Data Quality:        {"CLEAN" if self.state.data_validated else "ISSUES FOUND"}
  Critical Accounts:   {self.state.critical_accounts}
  High Risk Accounts:  {self.state.high_risk_accounts}
  Status:              COMPLETED
        """)
        return {"status": "completed"}


def kickoff():
    print("""
    ===================================================================
         RETENTION INTELLIGENCE FLOW - Powered by Claude Sonnet 4
    ===================================================================
    """)
    flow = RetentionIntelligenceFlow()
    flow.kickoff()


def plot():
    flow = RetentionIntelligenceFlow()
    flow.plot()


def run_with_trigger():
    import json, sys
    if len(sys.argv) < 2:
        raise Exception("No trigger payload provided.")
    trigger_payload = json.loads(sys.argv[1])
    flow = RetentionIntelligenceFlow()
    return flow.kickoff({"crewai_trigger_payload": trigger_payload})


if __name__ == "__main__":
    kickoff()
