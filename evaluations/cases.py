"""Version 1. Synthetic officer inputs and expected fields, fixed before the runs."""

from typing import Any

from pydantic_evals import Case

from db.seed import SAMPLES


def case(name: str, announcement: str, **expected: Any) -> Case:
    return Case(
        name=name,
        inputs={"announcement_text": announcement, "posted_date": "2026-10-20"},
        expected_output=expected,
    )


CASES = [
    case(
        "relative",
        "Resume Clinic this Thursday, 5-7pm in POST 318. Bring a resume. Pizza provided.",
        date="2026-10-22",
        time="17:00",
        end_time="19:00",
        location="POST 318",
    ),
    case(
        "workshop",
        "8bit hosts a Git workshop on Nov 3 at 6 PM in Holmes Hall 244. Bring a laptop.",
        date="2026-11-03",
        time="18:00",
        kind="Workshop",
        sigs=["8bit"],
    ),
    case(
        "missing",
        "Come to game night in the ACM lounge, bring friends!",
        date="",
        time="",
        end_time="",
    ),
    case(
        "panel",
        "Career panel Nov 10 at 5pm with three alumni.",
        date="2026-11-10",
        time="17:00",
        location="",
        end_time="",
    ),
    case(
        "ambiguous",
        "Come hang out and build with us Friday at 6pm in POST 302.",
        date="2026-10-23",
        time="18:00",
        location="POST 302",
    ),
    case(
        "past",
        "The fall kickoff was September 15, 2026 at 6 PM. Thanks for attending!",
        title="",
        date="",
        time="",
        description="",
    ),
    case(
        "study",
        "Study session Thursday Oct 22 at 6 PM in POST 318.",
        date="2026-10-22",
        time="18:00",
        end_time="",
        location="POST 318",
    ),
    case(
        "recap",
        "Thanks everyone who came to last week's meeting! Great turnout.",
        title="",
        date="",
        time="",
        description="",
    ),
    case(
        "online",
        "Online talk on accessibility via Zoom on Nov 12, 2026 at noon.",
        date="2026-11-12",
        time="12:00",
        kind="Talk",
        sigs=[],
    ),
    case(
        "general",
        "ACM general meeting tomorrow at 4pm. Share ideas for spring.",
        date="2026-10-21",
        time="16:00",
        kind="Meeting",
        sigs=[],
        location="",
    ),
    case(
        "away",
        "Join our social at Campus Center Ballroom on November 6 at 7 PM.",
        date="2026-11-06",
        time="19:00",
        location="Campus Center Ballroom",
        kind="Social",
    ),
    case(
        "range",
        "Grey Hats hosts a competition Nov 8 from 10 AM to 2 PM. Teams of three.",
        time="10:00",
        end_time="14:00",
        kind="Competition",
        sigs=["Grey Hats"],
    ),
    case(
        "rsvp",
        "Register by Oct 25 for the Oct 30 hackathon at 9 AM. RSVP https://example.org/hack",
        date="2026-10-30",
        time="09:00",
        kind="Hackathon",
        rsvp_link="https://example.org/hack",
    ),
    case(
        "joint",
        "hey! SWITCH + Game Dev are cohosting a workshop tmrw 5pm in POST 302. bring ur laptop!",
        date="2026-10-21",
        time="17:00",
        sigs=["SWITCH", "Game Dev"],
        kind="Workshop",
    ),
    case(
        "sponsor",
        "Networking mixer Nov 7 at 6 PM, sponsored by Example Labs. No food provided.",
        date="2026-11-07",
        time="18:00",
        kind="Networking",
        sigs=[],
        rsvp_link="",
    ),
]


def examples_for(text: str) -> list[str]:
    """Use a kind cue from the input, never the answer key, against a frozen seed snapshot."""
    recent = list(reversed(SAMPLES))
    same = [s for s in recent if s.kind.casefold() in text.casefold()]
    return [s.description for s in (same or recent)[:2]]


def mismatches(expected: dict[str, Any], actual: dict[str, Any]) -> list[str]:
    def canonical(value: Any) -> Any:
        return sorted(value) if isinstance(value, list) else value

    return [
        field
        for field, value in expected.items()
        if canonical(actual.get(field)) != canonical(value)
    ]
