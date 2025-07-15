"""Client for the HR system (HRIS) leave API: GET /v1/employees/{id}/leave-balance.

Retries transient failures (timeouts, 5xx), fails fast on client errors (4xx) and caches balances
for HRIS_CACHE_TTL_S seconds.
"""

import time
from dataclasses import dataclass

import httpx

from peoplebot.config import Settings

MAX_ATTEMPTS = 3
BACKOFF_S = (0.5, 1.0)  # wait before attempt 2, and before attempt 3


@dataclass(frozen=True)
class LeaveBalance:
    remaining_days: float
    as_of: str  # date of the HR system's last sync (YYYY-MM-DD)


class HRISUnavailable(RuntimeError):
    """The HR system did not answer successfully."""


class EmployeeNotFound(RuntimeError):
    """404: no leave record for this employee (contractors have none)."""


class HRISClient:
    def __init__(
        self,
        settings: Settings,
        http: httpx.Client | None = None,
        sleep=time.sleep,
        clock=time.monotonic,
    ) -> None:
        self._token = settings.hris_api_token
        self._http = http or httpx.Client(
            base_url=settings.hris_base_url, timeout=settings.hris_timeout_s
        )
        # The HR system allows 100 requests/min per client and balances only change when leave
        # approvals sync overnight, so a short in-process cache is safe. It is per instance and
        # is lost on restart, which is fine.
        self._cache_ttl_s = settings.hris_cache_ttl_s
        self._cache: dict[str, tuple[float, LeaveBalance]] = {}
        self._sleep = sleep
        self._clock = clock

    def get_leave_balance(self, employee_id: str) -> LeaveBalance:
        cached = self._cache.get(employee_id)
        if cached is not None and self._clock() - cached[0] < self._cache_ttl_s:
            return cached[1]
        balance = self._fetch(employee_id)
        self._cache[employee_id] = (self._clock(), balance)
        return balance

    def _fetch(self, employee_id: str) -> LeaveBalance:
        for attempt in range(1, MAX_ATTEMPTS + 1):
            try:
                response = self._http.get(
                    f"/v1/employees/{employee_id}/leave-balance",
                    headers={"Authorization": f"Bearer {self._token}"},
                )
            except httpx.TimeoutException:
                response = None
            if response is not None:
                if response.status_code == 200:
                    data = response.json()
                    return LeaveBalance(data["annual_leave_remaining"], data["as_of"])
                if response.status_code == 404:
                    raise EmployeeNotFound(employee_id)
                if response.status_code < 500:
                    # Other 4xx (expired token, bad id, 429) will not succeed on a retry.
                    raise HRISUnavailable(f"HRIS returned {response.status_code}")
            if attempt < MAX_ATTEMPTS:
                self._sleep(BACKOFF_S[attempt - 1])
        raise HRISUnavailable(f"HRIS unavailable after {MAX_ATTEMPTS} attempts")
