import asyncio

from pydantic_ai import capture_run_messages
from pydantic_ai.models.test import TestModel

from app import agent
from evaluations.cases import CASES, examples_for, mismatches


def test_cases_and_checks() -> None:
    assert len({c.name for c in CASES}) >= 15
    for case in CASES:
        assert case.expected_output
        assert not mismatches(case.expected_output, case.expected_output)
    assert mismatches({"time": ""}, {"time": "18:00"}) == ["time"]
    assert examples_for("Intro to Git workshop") == [
        "Practice branching and merging in a beginner's workshop."
    ]
    assert len(examples_for("A new social")) == 2


def blank_model() -> TestModel:
    return TestModel(
        custom_output_args={
            "title": "",
            "date": "",
            "time": "",
            "description": "",
            "location": "",
            "kind": "",
            "sigs": [],
            "outside_hosts": [],
            "missing_fields": [],
            "uncertain_fields": [],
            "source_quotes": {
                "title": "",
                "date": "",
                "time": "",
                "description": "",
                "location": "",
                "kind": "",
                "sigs": "",
            },
        }
    )


def test_new_drafts_use_warm_voice_without_changing_v1(monkeypatch) -> None:
    monkeypatch.setattr(agent, "build_gateway_model", blank_model)
    request = agent.DraftRequest(
        announcement_text="Hackathon Oct 30 at 9 AM", posted_date="2026-10-20"
    )
    with capture_run_messages() as messages:
        asyncio.run(agent.extract_draft(request))
    assert "warm, student-to-student" in str(messages)
    assert "Never invent" in str(messages)


def test_style_prompt_is_opt_in(monkeypatch) -> None:
    monkeypatch.setattr(agent, "build_gateway_model", blank_model)
    request = agent.DraftRequest(
        announcement_text="New workshop", posted_date="2026-12-01"
    )
    for examples in ([], ["Example wording"]):
        with capture_run_messages() as messages:
            asyncio.run(agent.extract_draft(request, examples=examples, warm=False))
        assert "warm, student-to-student" not in str(messages)
        assert ("Example wording" in str(messages)) == bool(examples)


def test_paired_evaluation_and_resume(tmp_path, monkeypatch) -> None:
    from evaluations import report, run

    async def immediate(self):
        pass

    monkeypatch.setattr(run, "RESULTS", tmp_path)
    monkeypatch.setattr(report, "RESULTS", tmp_path)
    monkeypatch.setattr(run, "CASES", CASES[:1])
    monkeypatch.setattr(report, "CASES", CASES[:1])
    monkeypatch.setattr(run.Pacer, "wait", immediate)
    monkeypatch.setattr(agent, "build_gateway_model", blank_model)
    monkeypatch.setattr(run, "build_gateway_model", TestModel)
    monkeypatch.setattr(run, "configure_tracing", lambda **kwargs: None)
    monkeypatch.setenv("LLM_MODEL", "test")
    asyncio.run(run.main())
    rows = report.snapshot()
    assert rows[0]["examples"] == []
    assert rows[1]["examples"]
    assert all(not row["fields_pass"] for row in rows)
    assert "0 / 1" in report.chart(rows)
    asyncio.run(run.main())
    assert report.snapshot() == rows
