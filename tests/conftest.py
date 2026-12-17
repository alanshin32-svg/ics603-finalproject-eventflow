from collections.abc import Iterator

import pytest
from pydantic_ai.models import override_allow_model_requests


@pytest.fixture(autouse=True)
def disable_hosted_tracing(monkeypatch: pytest.MonkeyPatch) -> None:
    # Empty values keep load_dotenv from restoring the developer's write token.
    monkeypatch.setenv("LOGFIRE_TOKEN", "")
    monkeypatch.setenv("LOGFIRE_SEND_TO_LOGFIRE", "false")


@pytest.fixture(autouse=True)
def disable_real_model_requests() -> Iterator[None]:
    with override_allow_model_requests(False):
        yield
