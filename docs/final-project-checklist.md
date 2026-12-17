# EventFlow work beyond the database take-home

The [proposal](proposal.md) defines the workflow. The take-home covers the schema,
sample data and one tested same-day location query. Track the remaining work here.

## Public demo and delivery

- [ ] Confirm the presentation slot. For a December 17 talk, add the public Cloud Run URL to the sign-up sheet by December 16 and record the three-minute backup demo before presentation day.
- [ ] Package FastAPI with a Dockerfile, deploy to public Cloud Run, test from another machine and redeploy automatically on merges to main.
- [ ] Create a dedicated app login with minimum per-table privileges. Load credentials from Secret Manager. Limit model spending and Cloud Run instances.
- [ ] Use only synthetic or permitted, sanitized public data. Explain the shared library before users paste text.

## Officer workflow

- [ ] Verify ACM form options and order. Load kinds, SIGs and rooms from Neon. Show source quotes alongside editable fields and keep the original visible.
- [ ] Validate required fields, dates and classifications. Normalize locations, flag unknown rooms and use the take-home query to show existing titles and start times. Require confirmation for conflicts, relative dates and uncertain kinds.
- [ ] Support edits and rejection. Save the announcement, event and field decisions atomically on approval. Preserve input and existing records on failure.
- [ ] Open a bookmarkable event page with copy buttons. Verify browsing and reopening saved work after restart without regenerating the draft.
- [ ] Confirm the embedding model and dimensions. Add pgvector by migration, embed saved records, handle missing embeddings and let officers search by meaning. Compare with keyword search.

## Evidence and tests

- [ ] Trace agent calls with Logfire. Version at least 15 Pydantic Evals cases with expected results. Check synthetic realism against at least five sanitized real announcements.
- [ ] Compare deterministic checks and an LLM judge with human judgments. Run the same cases with and without up to two saved style examples, keeping other settings fixed. Check for copied facts.
- [ ] Report settings, results, images and lessons in docs/EVALUATIONS.md. Time five manual entries versus EventFlow and count caught errors.
- [ ] Link all three proposal acceptance criteria to tests. Verify missing date/time blocks saving and preserves input and existing rows. Keep pytest model calls simulated.
- [ ] Confirm Ruff, mypy and pytest pass on main in GitHub Actions.

## Submission by December 18, 2026 at 11:59 p.m. HST

- [ ] Update AGENTS.md and the proposal. Add the architecture diagram, live URL and three-minute recording to the README. Ensure both instructors and both TAs have access.
- [ ] Save slides as docs/presentation.pdf. Rehearse within eight minutes plus two minutes for questions. Cover the task, architecture, agent, live workflow, coding challenge, saved evaluation result and next improvement.
- [ ] Write docs/reflection.pdf about one concrete experience and what you learned. Commit code, tests and evaluation materials. Confirm with TAs that files, app and video open.
