import httpx
import pytest

from peoplebot.bot import PeopleBot
from peoplebot.config import Settings
from peoplebot.hris_client import EmployeeNotFound, HRISClient, HRISUnavailable

SETTINGS = Settings(
    llm_api_url="https://llm-gateway.acme.example/v1",
    llm_api_key="",
    llm_model="acme-chat-medium",
    policies_dir="policies",
    log_level="INFO",
    hris_base_url="https://hris.acme.example",
    hris_api_token="test-token",
    hris_timeout_s=5,
    hris_cache_ttl_s=900,
)
BALANCE = {"annual_leave_remaining": 12.5, "as_of": "2025-07-14"}


class FakeClock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


def make_client(statuses, clock=None):
    """An HRISClient whose HTTP calls return the given statuses in order ("timeout" raises)."""
    calls = []

    def handler(request):
        status = statuses[min(len(calls), len(statuses) - 1)]
        calls.append(request)
        if status == "timeout":
            raise httpx.ReadTimeout("timeout", request=request)
        return httpx.Response(status, json=BALANCE if status == 200 else {})

    http = httpx.Client(transport=httpx.MockTransport(handler), base_url=SETTINGS.hris_base_url)
    client = HRISClient(SETTINGS, http=http, sleep=lambda s: None, clock=clock or FakeClock())
    return client, calls


def test_returns_the_balance():
    client, calls = make_client([200])
    balance = client.get_leave_balance("EMP-000123")
    assert (balance.remaining_days, balance.as_of) == (12.5, "2025-07-14")
    assert calls[0].url.path == "/v1/employees/EMP-000123/leave-balance"
    assert calls[0].headers["Authorization"] == "Bearer test-token"


def test_retries_timeouts_and_5xx_up_to_three_attempts():
    client, calls = make_client(["timeout", 503, 200])
    assert client.get_leave_balance("EMP-000123").remaining_days == 12.5
    assert len(calls) == 3


def test_gives_up_after_three_attempts():
    client, calls = make_client([503])
    with pytest.raises(HRISUnavailable):
        client.get_leave_balance("EMP-000123")
    assert len(calls) == 3


@pytest.mark.parametrize("status", [401, 403, 429])
def test_does_not_retry_client_errors(status):
    client, calls = make_client([status])
    with pytest.raises(HRISUnavailable):
        client.get_leave_balance("EMP-000123")
    assert len(calls) == 1


def test_404_means_no_leave_record():
    client, calls = make_client([404])
    with pytest.raises(EmployeeNotFound):
        client.get_leave_balance("EMP-000999")
    assert len(calls) == 1


def test_balances_are_cached_for_the_ttl():
    clock = FakeClock()
    client, calls = make_client([200], clock)
    client.get_leave_balance("EMP-000123")
    clock.now = 899
    client.get_leave_balance("EMP-000123")
    assert len(calls) == 1
    clock.now = 901
    client.get_leave_balance("EMP-000123")
    assert len(calls) == 2


def test_bot_answers_balance_questions_from_the_hr_system(tmp_path):
    client, _ = make_client([200])
    bot = PeopleBot(llm=None, policies_dir=tmp_path, hris=client)
    result = bot.reply("EMP-000123", "How many days off do I have left?")
    assert result["intent"] == "leave_balance"
    assert "12.5 days" in result["reply"] and "2025-07-14" in result["reply"]
