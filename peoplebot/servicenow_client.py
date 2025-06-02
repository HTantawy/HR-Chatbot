"""Creates HR cases in ServiceNow for the HR advisors' queue."""

import httpx

from peoplebot.config import Settings

ASSIGNMENT_GROUP = "HR Advisors - Tier 2"


class TicketError(RuntimeError):
    pass


class ServiceNowClient:
    def __init__(self, settings: Settings, http: httpx.Client | None = None) -> None:
        self._token = settings.servicenow_api_token
        self._http = http or httpx.Client(base_url=settings.servicenow_base_url, timeout=10.0)

    def create_hr_case(self, employee_id: str, topic: str) -> str:
        """Open a confidential HR case and return its number (e.g. HRC0012345).

        The employee's message is NOT copied into the case: the advisor contacts the employee
        directly, so sensitive details stay out of ServiceNow's searchable fields.
        """
        try:
            response = self._http.post(
                "/api/now/table/sn_hr_core_case",
                headers={"Authorization": f"Bearer {self._token}"},
                json={
                    "subject_person": employee_id,
                    "assignment_group": ASSIGNMENT_GROUP,
                    "short_description": f"PeopleBot escalation: {topic}",
                    "confidential": True,
                },
            )
        except httpx.HTTPError as exc:
            raise TicketError("ServiceNow unreachable") from exc
        if response.status_code != 201:
            raise TicketError(f"ServiceNow returned {response.status_code}")
        return response.json()["result"]["number"]
