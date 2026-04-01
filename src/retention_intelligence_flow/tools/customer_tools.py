import json
from crewai.tools import BaseTool
from pydantic import Field, BaseModel
from typing import Type
from retention_intelligence_flow.mock_data.customers import CUSTOMER_ACCOUNTS


class CustomerDataInput(BaseModel):
    pass


class FetchCustomerDataTool(BaseTool):
    name: str = "Fetch Customer Data"
    description: str = (
        "Retrieves consolidated customer account data including usage metrics, "
        "support metrics, engagement metrics, renewal dates, and ARR. "
        "Use this tool to get the raw data needed for risk scoring."
    )
    args_schema: Type[BaseModel] = CustomerDataInput

    def _run(self) -> str:
        return json.dumps(CUSTOMER_ACCOUNTS, indent=2, default=str)


class AccountDetailInput(BaseModel):
    account_id: str = Field(description="The account ID to look up, e.g. ACC-001")


class FetchAccountDetailTool(BaseTool):
    name: str = "Fetch Account Detail"
    description: str = (
        "Retrieves detailed information for a specific customer account by ID. "
        "Provide the account_id (e.g. 'ACC-001')."
    )
    args_schema: Type[BaseModel] = AccountDetailInput

    def _run(self, account_id: str) -> str:
        for account in CUSTOMER_ACCOUNTS:
            if account["account_id"] == account_id:
                return json.dumps(account, indent=2, default=str)
        return json.dumps({"error": f"Account {account_id} not found"})


class SupportTicketInput(BaseModel):
    account_id: str = Field(description="The account ID to look up ticket themes for")


class FetchSupportTicketThemesTool(BaseTool):
    name: str = "Fetch Support Ticket Themes"
    description: str = (
        "Retrieves categorised support ticket themes for a specific account. "
        "Provide the account_id."
    )
    args_schema: Type[BaseModel] = SupportTicketInput

    def _run(self, account_id: str) -> str:
        ticket_themes = {
            "ACC-001": {
                "themes": [
                    {"category": "API Performance", "count": 7, "trend": "increasing"},
                    {"category": "Data Sync Failures", "count": 5, "trend": "stable"},
                    {"category": "Dashboard Loading", "count": 4, "trend": "increasing"},
                    {"category": "User Permissions", "count": 2, "trend": "stable"},
                ],
                "escalations": 3,
                "avg_resolution_hours": 72,
                "recent_verbatim": [
                    "API latency has made our integration unusable for real-time workflows",
                    "We're evaluating alternatives if this isn't resolved by end of Q2",
                ]
            },
            "ACC-003": {
                "themes": [
                    {"category": "Compliance Module Bugs", "count": 10, "trend": "increasing"},
                    {"category": "Data Export Failures", "count": 6, "trend": "increasing"},
                    {"category": "SSO Integration", "count": 4, "trend": "stable"},
                    {"category": "Reporting Accuracy", "count": 4, "trend": "increasing"},
                ],
                "escalations": 6,
                "avg_resolution_hours": 96,
                "recent_verbatim": [
                    "Our compliance team can no longer rely on the module for audit readiness",
                    "CTO has asked us to prepare a vendor review - need this resolved urgently",
                    "We paid for 4 modules but are only getting value from 1",
                ]
            },
            "ACC-005": {
                "themes": [
                    {"category": "Onboarding Gaps", "count": 4, "trend": "stable"},
                    {"category": "Feature Discoverability", "count": 3, "trend": "increasing"},
                    {"category": "Performance Issues", "count": 2, "trend": "stable"},
                    {"category": "Billing Questions", "count": 2, "trend": "stable"},
                ],
                "escalations": 1,
                "avg_resolution_hours": 48,
                "recent_verbatim": [
                    "We never got a proper onboarding - still don't know how to use half the features",
                    "Starting to wonder if we chose the right platform for our needs",
                ]
            },
        }
        if account_id in ticket_themes:
            return json.dumps(ticket_themes[account_id], indent=2)
        else:
            return json.dumps({"themes": [], "escalations": 0, "note": f"No significant ticket patterns for {account_id}"})
