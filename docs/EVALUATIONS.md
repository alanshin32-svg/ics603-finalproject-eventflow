# EventFlow draft evaluation

Both prompts passed **14 of 15 cases**. Adding saved descriptions produced no measurable improvement on these checks. Keep the simpler prompt for officers and review every draft before saving.

![Both runs passed 15 field checks and 14 description checks out of 15](../evaluations/v1.svg)

## Experiment

The [version 1 dataset](../evaluations/cases.py) fixes 15 synthetic announcements, expected fields and a posting date of October 20, 2026. Each went through EventFlow's extraction agent and missing-field rules twice. Both runs used gpt-6.1-sol via the course Responses gateway with default sampling settings and a 30-second extraction timeout.

The baseline used the original public prompt. The only change was an instruction block with one or two sample descriptions for tone and length. A literal event kind in the announcement selects matching examples from the reversed seed list. Otherwise we use the last two entries. This keeps the library fixed across runs. No saved user events were read or written.

| Check | Baseline | With examples |
| --- | ---: | ---: |
| All specified fields matched | 15/15 | 15/15 |
| Description grounded | 15/15 | 15/15 |
| Description usable | 14/15 | 14/15 |
| Passed all checks | 14/15 | 14/15 |

Pydantic Evals checks the selected fields for each case exactly, ignoring SIG order. The tests include empty fields, relative dates, recaps, joint hosts and a registration deadline. A pass covers only the asserted fields.

The [judge rubric](../evaluations/run.py) asks the same model to score factual support and concise student-facing usefulness independently. Each call presents two descriptions in alternating order with the announcement and no condition labels. Both criteria must pass. For a recap the description must be empty. Using the same model as writer and judge risks shared blind spots. One run per condition cannot establish equivalence or measure how well the prose matches ACM's voice.

## Human review

The project owner reviewed three drafts with their announcements and the context of the separate form fields. The first two ratings preceded disclosure of individual judge scores. The hackathon review followed discussion of the RSVP issue.

| Case and variant | Human | Judge | What the reviewer checked |
| --- | --- | --- | --- |
| joint, with examples | Pass | Pass | Both organizers, room and laptop instruction survived the rewrite. |
| sponsor, baseline | Pass | Pass | The draft named the sponsor and preserved the warning that food would be unavailable. |
| rsvp, baseline | Pass | Fails usability | The reviewer found the description factual and usable with the separate RSVP link, but the wording felt stilted. |

The judge agreed on **2 of 3 drafts (66.7%)**. All three passed human review. This small sample cannot tell us how well the judge identifies unacceptable drafts.

## What the scores missed

Both hackathon drafts correctly extracted the October 30 start, distinguished the October 25 deadline, and put the link in the RSVP field. The judge saw only the descriptions and penalized both for omitting that link. A better follow-up would show the judge the separate RSVP field and check whether students can find the link anywhere in the published event. The reported scores preserve the original rubric.

## Follow-up on tone

The original draft read “Join the hackathon on October 30 at 9 AM. Register by October 25.” It conveyed the details, but the review highlighted a gap in the rubric. Factuality and usability alone do not measure how inviting the description sounds.

New drafts use a conversational invitation or an occasional relevant question while preserving deadlines and avoiding unsupported claims. The v1 runner disables this change for both conditions. The scores above do not measure the new voice. A follow-up comparison should ask students which version they would publish and score tone separately from accuracy.

## Realism check

The [ACM Mānoa website](https://acmmanoa.org/) lists 8bit, Grey Hats, SWITCH and Game Dev and shows how groups share billing and use campus room identifiers. The workshop, competition and joint cases use those patterns. Five fictional Discord-style reference posts supplied separately covered careers, crafts, networking, resume help and games. Comparing them with the dataset showed shared patterns in relative dates, time ranges, room names, bring lists and RSVP deadlines. Those posts were longer, with emoji, headings and bullet lists. The short evaluation cases underrepresent that formatting. The five posts are synthetic and do not validate performance on private Discord messages.

## Workflow checks with longer posts

These checks use the [longer synthetic announcements](eventflow_synthetic_announcements.md)
and are separate from the 15 scored cases. The public app generated drafts with
dates adjusted to matching weekdays in 2027. A local API session saved and reopened
posts 2–5 in a Neon transaction with embedding calls disabled, then rolled back
and verified that the temporary event IDs were absent.

| Scenario | Observed result |
| --- | --- |
| Career talk | Reopened the public saved event and copied its RSVP link separately from the host URL. |
| Craft Night | Both SIGs survived approval. ICSpace matched POST 318B. |
| Networking Night | Both hosts retained their order. The second host had no URL. |
| Resume workshop | The draft preserved the September 26 deadline and September 28 event. It omitted the inferred-year warning, prompting a review-page check against the date quote. |
| Game development | The date resolved to Friday, September 24. End time and RSVP stayed blank. |
| Schedule | POST318 matched POST 318. An open-ended overlap raised a potential conflict, an explicit overlap raised a confirmed conflict, and a start at the previous end was accepted. |
| Invalid edits | Missing start, reversed times, past date and invalid RSVP were rejected. The saved start time remained unchanged. |

On the public library, “preparing for a job interview” produced zero keyword
matches. Semantic search returned Career Panel, Resume Review Day and Exploring
Careers in Emerging Technology as the top three. This single query illustrates
where meaning helps. Rankings depend on the saved library.

## Reproduce and inspect

Review [all 30 drafts, trace IDs, expected values and judge reasons](../evaluations/v1.json) without spending model credits. Search for `relative` to see how Thursday became October 22 and why the officer was asked to confirm it.

From a clean checkout with the course gateway, token and model configured in the environment, run these commands.

```sh
uv run python -m evaluations.run
uv run python -m evaluations.report
```

The first command schedules 30 paid draft calls and 15 paired judge calls with starts spaced 6.5 seconds apart. Completed checkpoints in ignored `evaluations/results/` are reused. Use a fresh checkout when changing settings or repeating the experiment. The second command rebuilds the JSON and SVG offline. Pytest uses simulated models.

Logfire ran locally with message content disabled. The console showed extraction and judge calls to gpt-6.1-sol, including the first extraction at 22:10:36 and final judge call at 22:15:22. The evaluation disables hosted export. The web app enables hosted export only when a Logfire write token is supplied through `LOGFIRE_TOKEN`.
