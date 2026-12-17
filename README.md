# EventFlow

[Open EventFlow on Cloud Run](https://eventflow-443205028194.us-west1.run.app)

[Evaluation report and chart](docs/EVALUATIONS.md) · [Synthetic announcements](docs/eventflow_synthetic_announcements.md) · [Submission checklist](docs/final-project-checklist.md)

Try a synthetic announcement such as “Intro to Git workshop hosted by 8bit
on Jan 20, 2027 at 6 PM in POST 318.” Set the posted date to 2026-12-16.
Or use **Try an example** for a relative date. Check the source quotes, edit the
draft and confirm the details. Approval publishes the original text and reviewed
fields to the shared library. Only use public or synthetic material. Open Saved
events to filter, reopen and copy fields from earlier approvals.

```mermaid
flowchart LR
    A[Officer browser] --> B[FastAPI on Cloud Run]
    B --> C[Pydantic AI]
    C --> D[Course model gateway]
    B -->|Embedding requests| D
    C -->|Trace metadata| I[Logfire]
    B -->|Event and query embeddings| D
    B --> E[(Neon PostgreSQL + pgvector)]
    F[Secret Manager] --> B
    G[GitHub Actions] --> H[Cloud Build]
    H --> B
```

## Cloud Run

The deployment target is the `eventflow` service in `us-west1`. The Dockerfile
starts FastAPI on Cloud Run's assigned port. The source upload includes only
application code, the HTML page, container build files and locked dependencies.
Supply the course token, gateway and restricted database URL via Secret Manager.
The runtime login can read reference lists and read or insert event records.
The GitHub deployment uses a dedicated Cloud Build service account.

After a first deployment, configure GitHub Workload Identity Federation for
this repository's main branch and set the repository variable
`EVENTFLOW_WIF_PROVIDER` to the provider resource name. Until it is set, the
deploy job stays disabled. Successful pushes to main then deploy the tested
source to the same service, retaining its runtime settings and URL.

## Search saved events

On [Saved events](https://eventflow-443205028194.us-west1.run.app/events),
type “learn version control” and compare the keyword filter with **Search by meaning**.
The latter ranks up to five saved events by cosine distance to the query. Open a
result to see its original announcement. Each submitted query and new approval
uses the course gateway's `text-embedding-3-small` model.

After applying migrations and seeding, run `uv run python -m db.backfill` from the
project root with a maintenance login. This sends only missing events for embedding.
Rerun after a gateway outage. The Cloud Run login does not need UPDATE permission.
Use PostgreSQL with the vector extension available for the database tests.

## Local development

Turn ACM announcements into event drafts for officer review. Paste an
announcement and its posted date to extract title, description, date, time,
location, SIGs, optional outside hosts, and kind with source quotes and missing/uncertain flags. Python
also checks for missing date and time. Only explicit approval saves a draft.

`POST /draft` returns `sigs` as an array of names and `source_quotes.sigs` as
the supporting excerpt. Each `outside_hosts` entry has a name, optional URL,
sort order (starting at 0 by default), and source quote. Both lists can be empty.

After applying the migrations, run `uv run python db/seed.py` once on an empty
database. The synthetic fixtures include two events in POST 318 on October 22,
2026, a joint SIG workshop, and a panel with multiple outside hosts.

Install dependencies with `uv sync`, then start the app:

```bash
uv run fastapi dev app/main.py
```

Set these environment variables, or copy `.env.example` to a local `.env` and
fill its empty values. Existing environment values take precedence over `.env`.
Keep credentials in the environment or the untracked `.env` only.

```dotenv
LLM_API_TOKEN=
LLM_API_GATEWAY=
LLM_MODEL=
DATABASE_URL=
LOGFIRE_TOKEN=
```

`LLM_API_TOKEN` is the course gateway token, `LLM_API_GATEWAY` is its OpenAI
compatible base URL, and `LLM_MODEL` is the model identifier confirmed by the
course gateway. Extraction uses the Responses API for structured-output tool
calls, as required by models such as `gpt-6.1-sol`. No model name is hardcoded.
Set `DATABASE_URL` to a migrated PostgreSQL database with pgvector. The app
uses a restricted login in production. Use a separate development database
with permission to insert test reference rows for pytest. The optional
`LOGFIRE_TOKEN` enables hosted traces. Pytest disables hosted export.

Run the project checks:

```bash
uv run ruff check
uv run mypy
uv run pytest
node tests/page-smoke.cjs
```

Tests prohibit real model requests and use simulated model output. They verify
validation, the route-to-agent-to-rule flow, typed output, and safe errors. The
Node smoke check executes the page script with minimal DOM/fetch stand-ins;
it is not browser verification. These checks do not establish
real extraction accuracy. The [evaluation report](docs/EVALUATIONS.md)
compares two prompts on 15 cases and covers the longer workflow checks.
Every real draft requires human review, especially proposed relative dates.

Blank announcements or missing/invalid posted dates return 422 before
extraction. Missing gateway configuration returns 503; gateway or structured
output failures return a generic 502. The page keeps your inputs, clears the
previous result when submitting, and allows retrying. The database tests require a migrated DATABASE_URL and roll back their writes.
