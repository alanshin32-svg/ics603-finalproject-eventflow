"""Use Logfire for agent timing and usage without recording request contents."""

import os

import logfire
from dotenv import load_dotenv


def configure_tracing(*, evaluation: bool = False) -> None:
    load_dotenv()
    logfire.configure(
        service_name="eventflow-evals" if evaluation else "eventflow",
        send_to_logfire=False if evaluation else bool(os.getenv("LOGFIRE_TOKEN")),
        console=logfire.ConsoleOptions(
            colors="never", include_attributes=False, span_style="simple"
        ),
        inspect_arguments=False,
    )
    logfire.instrument_pydantic_ai(include_content=False, include_binary_content=False)
