# EventFlow final project audit

Submission deadline is Friday, December 18, 2026 at 11:59 p.m. HST. Check access before the deadline.

## Application (50 points)

- [x] **Core workflow (15).** [Open EventFlow](https://eventflow-443205028194.us-west1.run.app), review a structured draft against the announcement and quotes, then approve and [reopen a saved result](https://eventflow-443205028194.us-west1.run.app/events/83). Neon stores the announcement, event, hosts and field decisions.
- [x] **Semantic feature (10).** [Saved events](https://eventflow-443205028194.us-west1.run.app/events) ranks pgvector embeddings. Try "preparing for a job interview" with the keyword filter and then Search by meaning. The library may change.
- [x] **Evaluation (10).** [Report and chart](EVALUATIONS.md), [15 cases](../evaluations/cases.py), [paired results](../evaluations/v1.json) and [rubric](../evaluations/run.py). Both prompts passed 14/15. The judge agreed with two of three human reviews. Logfire showed the agent and model spans inside the draft request.
- [x] **Tests and CI (5).** The [proposal](proposal.md) links all three acceptance criteria to tests. [Main workflow](https://github.com/alanshin32-svg/ics603-finalproject-eventflow/actions/workflows/tests.yml) runs Ruff, mypy and pytest. Verify again after final merges.
- [x] **Deployment and spending controls (5), infrastructure.** Public Cloud Run URL checked from another device. Automatic deployment, one-instance limit, Secret Manager, dedicated runtime role and table grants verified.
- [ ] Confirm the active course app key has a spending cap in the course dashboard, including after any key rotation.
- [x] **Repository (5), code and access.** Public repository, pull requests, locked dependencies, Dockerfile, agent instructions, proposal, README app link and architecture diagram.
- [ ] Add the three-minute video link to the [README](../README.md) and check playback signed out.

## Presentation (30 points)

- [ ] Confirm the slot and URL entry. The URL was reported submitted. The rubric requires a three-minute recording before presentation day.
- [ ] **Task, architecture and agent (10, 2 minutes).** Trace a draft through the README diagram. The model extracts fields. Python checks the schedule, calls the embedding service and writes approved records.
- [ ] **Live demo (15, 3 minutes).** Start from one synthetic announcement, check evidence, correct or confirm a field, save and reopen. Use the backup video if needed.
- [ ] **Building it (5, 1 minute).** Explain the missing-year warning and show a scored v1 case. The RSVP case illustrates how the judge missed the separate link field. The later resume workshop was a separate workflow check.
- [ ] **Next improvement (30 seconds).** Explain how to evaluate tone or show the judge the complete form. Keep the talk and demo under eight minutes, followed by two minutes of questions.
- [ ] Commit slides as `docs/presentation.pdf`.

## Individual reflection (10 points)

- [ ] Write about one concrete experience, what happened and what you and the agent each did (5).
- [ ] Explain what you learned and where you would want help next time (5). Commit about one page as `docs/reflection.pdf`.

## Final access check

- [ ] Confirm with the TAs that the files open, the public workflow works and the video plays. Public availability alone cannot confirm their review.

## Optional follow-up from the proposal

A timed comparison with manual entry and a larger sample of permitted real announcements would strengthen the evidence. The current five long examples are synthetic.
