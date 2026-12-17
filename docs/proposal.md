Alannah Shinde
ICS 603 Fall 2026: Final Project Proposal
EventFlow: event intake assistant for ACM at UH Manoa
Project goal
A web app that helps ACM officers turn informal event announcements into reviewed event drafts,
filled in to match the ACM website's event form.
Intended user and problem
The user is an ACM officer who adds events to the ACM website through its admin form. The form
requires a title slug, image, description, event date and time, and kind, and also has optional
location, RSVP link, SIGs, ACM co-hosting and outside hosts. Announcements arrive as free text (a message, an email,
a post), so the officer re-types each detail and selects the kind and participating SIGs.
Some events could be missed, information on events could be wrong, and making a description for
the event can take a while. Only predetermined “kinds” of events can be selected and sometimes the
user is unsure what to classify them as (see the Kind list under Data source and access).
Although slug is a needed requirement, the ACM site generates it automatically, so EventFlow does
not have to draft it. The user will still need to upload an event image manually through the ACM
website.
Example input
Posted Oct 20, 2026 (Tuesday). “Resume Review Day! This Thursday 5-7pm in POST 318. Bring a
printed resume and ACM officers and industry volunteers will give you feedback. Pizza provided.”
Expected draft: Title “Resume Review Day”; Date 2026-10-22; Start 17:00, end 19:00; Location POST 318; SIG
blank (general ACM event); Kind Networking (the officer confirms); Description drawn only from the
text, including that it runs 5-7 PM, and worded in the style of past ACM event descriptions. “This
Thursday” is resolved using the posted date, and the officer confirms it.
Sample input set
Five additional [synthetic announcements](eventflow_synthetic_announcements.md) support
manual review of hosting, classification and RSVP extraction. They retain public ACM
Mānoa and SIG names and campus locations. Event details, outside hosts and URLs are
fictional. The examples exclude personal information and verbatim Discord messages.

Eight synthetic inputs with the result I expect. Real ACM announcements will replace or join them
where allowed (see Data source). Expected results assume the SIG list includes SWITCH, ICSpark,
8bit, Grey Hats, Ballroom Dance, PANDA and Game Dev and use the Kind list defined under Data source and access
(Workshop, Social, Talk, Hackathon, Networking, Competition, Meeting, Other). To test whether
EventFlow can detect potential scheduling conflicts, I may add a synthetic event to the database with
the same date, time, and location as one of the test inputs.
# Input (posted date) Expected result Type
1 Resume Review Day! This Thursday
5-7pm in POST 318. Bring a printed
resume... Pizza provided. (Oct 20)
All fields drafted as in the example above. date
2026-10-22, 17:00–19:00, location POST 318, kind
Networking (confirmed by officer).
Synthetic
2 Intro to Git workshop, Nov 3, 6:00 PM,
Holmes Hall 244, hosted by the 8bit.
(Oct 20)
Title Intro to Git; date 2026-11-03; time 18:00;
location Holmes Hall 244; SIG 8bit; kind
Workshop.
Synthetic
# Input (posted date) Expected result Type
3 Come to our game night in the ACM
lounge, bring friends! (Oct 20)
Flag: date and time missing. Nothing saved. Synthetic
4 Career panel Nov 10 at 5pm with three
alumni. (Oct 20)
Date 2026-11-10; time 17:00; kind Talk (or
Networking, officer confirms). Location is optional,
so it is left blank with a notice, not an error or
inventing one.
Synthetic
5 Come hang out and build something
with us Friday at 6pm in POST 302.
(Oct 20)
Date 2026-10-23; time 18:00; location POST 302.
Kind is unclear, so it is flagged as uncertain
(Social or Other) and the officer picks.
Synthetic
6 Join us for the fall kickoff on Sept 15 at
6pm in POST 318. (Oct 20)
Flag: date is in the past. Synthetic
7 Study session Thursday Oct 22 at 6pm
in POST 318. (Oct 20)
Potential conflict with Resume Review Day
(17:00–19:00). The study session has no stated
end time. Confirm before saving.
Synthetic
8 Thanks everyone who came to last
week's meeting! Great turnout. (Oct
20)
No event found. Message shown; nothing saved. Synthetic
All eight are synthetic and labeled that way. I will check that they resemble real ones by comparing
them against 5 or more of my own past ACM announcements (public posts, personal details
removed).
Expected result and value
After the officer approves, they see a structured draft of the text-based event fields in the same field
order as the ACM site's event form, with a copy button per field, and the event is saved with its
original announcement so they can find and reuse it later. To show it improves current work, I will time
5 announcements entered by hand versus with EventFlow, and count how many drafts with a missing
or wrong required field were caught before the officer entered them on the site.
Big-picture sketch
(1) box to put pasted announcement and posted date with TODAY button on side, (2) the drafted fields in
the ACM form's order, each with its source quote and a copy button (3) checks and flags, (4) similar past
events, (5) approve or reject (and edit) button, (6) saved events and search (says search: career events
[view original text])
Workflow or component sketch
? Later: flyer converts to webp? (needed to upload to site, but unnecessary to project right now)
? Semantic search?
? Do people want/can it be integrated with the site?
Update after instructor feedback (the sketch above is unchanged): in the “LLM extracts fields, chooses KIND”
step, the backend also loads up to two past saved descriptions of the same kind from the database and gives
them to the model as style examples only. Python normalizes rooms before checking for conflicts.
Data source and access
• Past ACM event announcements that were already posted publicly, plus synthetic announcements
I write myself. Personal details (phone numbers, personal emails, student names) will be removed
before use, however events do not typically have these. Past event descriptions already published
on the ACM site may also be used as style examples for the description (see LLM role).
• Kind list (single source of truth): Workshop, Social, Talk, Hackathon, Networking, Competition,
Meeting, Other. I will copy this list once, exactly, from the ACM site's event form, store it as the
Kinds reference table, and use that table everywhere (the model prompt, validation, sample
inputs). If the form differs from this list, the form wins and this proposal's examples are updated to
match.
• The ACM form lists SWITCH, ICSpark, 8bit, Grey Hats, Ballroom Dance, PANDA and Game Dev.
• Known rooms list: a short hand-made list of rooms ACM uses (e.g. POST 318, POST 318B, POST 302,
Holmes Hall 244, Campus Center Ballroom, Campus Center Executive Dining Room and
ITC 105AB), used to normalize locations (see Check and flag).
• These lists are reference data, not personal information.
• Permission: I will use only announcements I am allowed to share and ask the other officers before
using anything that was not public. No sensitive data and no PII. If any data might be sensitive I
will contact the instructors before collecting it.
Up to three core features
1 Extract and classify: draft title, date, start time, optional end time, location, SIGs, outside hosts, description and a kind
from the Kind list, each with the quote it came from. The description is worded in the style of past
ACM descriptions, but every fact in it comes only from the announcement.
2 Check and flag missing title, date, start time or description, past dates, invalid kinds
and end times that do not follow the start on the same day. Check for confirmed overlaps
and potential conflicts at the same normalized location (see Human review).
3 Review, save, and search: the officer approves, edits, or rejects; approved drafts are saved with
their announcement and shown in the ACM form's field order with copy buttons; past events can
be searched by meaning.
Drafting checks for missing dates and times. During approval the officer can correct
fields and confirm the classification. The app validates the latest values, checks the
room schedule before saving and lets officers filter saved events by title, kind or room.
LLM role
Initial extraction uses the course gateway's gpt-6.1-sol model, selected through
LLM_MODEL, with Pydantic AI structured output over the Responses API. Model names
remain configurable rather than hardcoded.
The model reads the announcement text, the posted date, the SIG list and the Kind list.
Only the evaluation variant adds up to two past descriptions as style examples.
It returns title, date (ISO, YYYY-MM-DD), start time
and any stated end time (24-hour HH:MM), location, description (1 to 3 sentences, including
the end time if mentioned), RSVP link, ACM co-host flag, all hosting SIGs from the reference list, outside hosts in
announcement order, kind (one value from the list), a list of missing fields, a list of uncertain
fields, and a source quote for each field. It must not invent values: anything absent from the text is left
empty and flagged. The slug is not written by the model since it already is written by the ACM
website.
The initial extraction slice uses the announcement, posted date, and this proposal's Kind
and SIG lists as prompt reference data; it does not load reference tables or saved
descriptions. New drafts use a warm, student-to-student invitation grounded in the
announcement. A specific activity or a short question can open the description.
Preserve deadlines, attendee instructions and exclusions. Keep the RSVP URL in its
own field. Never add unsupported perks, requirements or activities.
Relative dates are proposed using the posted date and flagged for human confirmation.
A retrospective message with no upcoming event leaves event fields and quotes empty
rather than inventing an event. The Python date/time absence check runs after extraction.
Style examples for the description. Limiting the description to facts in the text can make it flat, so
the experimental prompt includes one or two past saved descriptions as examples of ACM's tone, length, and
phrasing. The experiment uses the last seed entries matching a kind mentioned in the input,
falling back to the last two entries overall. The prompt tells the model that the examples are for style only: facts
(names, dates, times, rooms, food, speakers) must come from the new announcement, and nothing
from an example may be copied in as a fact. The description's source quote must still come from the
announcement, and the officer reviews it before saving. Later, once semantic search exists
(Embeddings and RAG lessons), the examples can be the most similar past events instead of the
most recent.
Data use
The app looks up the Kind, SIG, and known rooms lists to validate the model's choices; the saved
events to detect same-location, same-day events and to find similar events; and the saved
descriptions to pick style examples for the prompt. It never reads member accounts or personal
information.
Saved records

On approval, EventFlow saves the announcement, event and field decisions together in
one PostgreSQL transaction on Neon. Rejected or incomplete drafts leave no records.
Saved work survives restarts. Seven of the eight tables have a generated integer primary
key called `id`. The junction table uses the two referenced IDs as its primary key.
All columns are required unless marked optional. All references
are integer foreign keys. The database records entry, approval and review timestamps automatically.

| Table | Required columns besides id | Optional columns |
| --- | --- | --- |
| `announcements` | `original_text` (text), `posted_date` (date), `entered_at` (`timestamptz`) | None |
| `events` | `announcement_id`, `title` and `description` (text), `event_date` (date), `start_time` (time), `kind_id`, `show_acm_as_host` (boolean, default false), `approved_at` (`timestamptz`) | `end_time` (time), `location` and `location_key` (text), `room_id`, `rsvp_link` (text) |
| `kinds` | `name` (text) | None |
| `sigs` | `name` (text) | None |
| `event_sigs` | `event_id`, `sig_id` (composite primary key) | None |
| `outside_hosts` | `event_id`, `name` (text), `sort_order` (integer) | `url` (text) |
| `rooms` | `name` and `normalized_key` (text) | None |
| `review_decisions` | `event_id`, `field_name` and `decision` (text), `reviewed_at` (`timestamptz`) | `original_value` and `source_quote` (text) |

- **Announcements and events.** Each event references one announcement. A unique
  `announcement_id` limits each announcement to zero or one event. Original text,
  titles and descriptions cannot be blank. Announcement text and event titles may repeat.
  Record entry and approval separately. Use the posted date to resolve relative dates.
- **Time.** Use Hawaii local time. An optional end must be later than the start on
  the same calendar day. Never infer an end time from a missing value.
- **Hosts.** Events and SIGs have a many-to-many relationship. An event can have
  zero or more distinct SIGs and independently zero or more outside hosts or sponsors. Each
  outside host belongs to one event and needs a nonblank name. Only include a URL
  supplied for that host. Python defaults sort order to list position starting at 0.
  Positions must be unique within the event. Show evidence for the SIG selection
  and each outside host. Leave both lists empty when no hosts are identified.
- **Reference lists.** Every event has one kind and at most one
  recognized room. Each can appear on many events. Names must be nonblank and
  unique within each list. Ignore case for kinds and SIGs. Verify both lists against
  the ACM form before seeding. Each room also has a unique nonblank key derived
  by Python using the same normalization as event locations.
- **Location.** Only the approved wording is editable. Python derives the comparison
  key and room reference together whenever the location changes. The wording and
  key must both be present or both absent. An unknown location retains both values
  with no room reference. Clearing the location clears all three columns.
- **Reviews.** Each decision belongs to one event. The pair of event and field is unique.
  Allowed fields are `title`, `description`, `event_date`, `start_time`, `end_time`,
  `location`, `kind`, `sigs`, `outside_hosts`, `rsvp_link` and `show_acm_as_host`. Review each host list as one field.
  Store the original announcement excerpt as evidence and use the linked rows for
  the approved hosts. Record the AI suggestion and its supporting quote when
  available. A field can be `approved`, `edited` or `rejected`. Read the final value from
  the event and its references. Rejecting an optional suggestion can leave that field empty.
- **Deletion.** Use RESTRICT for the announcement, kind, SIG and room references.
  Deleting an event cascades to its reviews, SIG links and outside hosts. The
  announcement and SIG reference records remain intact.


Create Event and Saved Events are the two main views. Approval opens a stable event
page at /events/{id}. Officers can reopen it after a restart from a bookmark or the
shared Saved Events library, see approved fields, original text, source quotes and
review decisions, and copy individual fields without another model call. The public
demo uses only synthetic or sanitized public announcements and has no individual accounts.
Searchable text
Saved Events filters titles, kinds and locations as the officer types. Search by meaning
embeds the submitted phrase with text-embedding-3-small. On approval the same model
embeds the title, kind, description and original announcement. The optional events.embedding
column holds 1,536 dimensions in pgvector on Neon. The five nearest indexed events
are ranked by cosine distance. If embedding fails, approval still saves the event and
the keyword filter remains available. A maintenance job can index missing events later.
An officer might search “career events for new
students” to find similar past events and reuse their wording. Later I will test whether semantic search
beats keyword search, and whether it picks better style examples for new descriptions than “most
recent of the same kind.”
Human review
Campus Center Dining Room is treated as shorthand for the Executive Dining Room.
CC Ballroom and the full Information Technology Center room name match their
registered venues. Unlisted venues display a notice and can still be saved with
the supplied wording. A date flag without an explanation asks the officer to
confirm the event date before saving.
ICSpace, ICSpace (POST 318B), POST 318B and POST318B share one room and conflict
check. Preserve the officer's wording and keep POST 318 distinct. When the model
infers the year from the posting date, ask the officer to confirm the proposed
year in plain language. If the proposed four-digit year is absent from the
date quote and the model has not flagged the date, the review page prompts
the officer to check the year independently.
When an officer tries to save an event more than one calendar year from today
in Hawaii, show the full date and ask them to check the year. Require a second
confirmation before saving, even without a room. Show conflicts in the same step.
Editing the draft clears confirmation.
The description grows and shrinks as the officer edits. Short source quotes appear inline.
Quotes longer than 160 characters or spanning more than two lines open from a labeled
control beside the field. The officer approves, edits, or rejects before
anything is saved. Relative dates (“this Thursday”), uncertain kinds, and scheduling warnings
always need confirmation. The original text stays visible. In version one the officer copies the
approved fields into the ACM site's form themselves.
The optional RSVP field holds an explicit registration link. Show ACM as a host
lets the officer include ACM alongside other hosts. When no other hosts are selected,
the ACM website lists ACM automatically. Officers can reject the entire draft without
saving anything. Editing resets confirmations. Approved announcements, evidence
and events are public, so users must remove personal information before drafting.
Scheduling warnings. When the officer submits the reviewed draft, compare saved events
on that date with the same nonempty normalized location. If either event ends at or before
the other starts, there is no warning. Otherwise, two known end times give a confirmed
overlap. If either end is unknown, show a potential conflict. Show the saved event's title
and start time and require explicit confirmation for either warning before saving.
Officers can confirm two events in the same room on the same day.
One failure case
Input: “Come to our game night in the ACM lounge, bring friends!” (no date or time). What fails: the
date and time cannot be determined. What the user sees: “Initially missing: date, time”
highlighted, and the save button disabled until they provide them. What must remain unchanged: no
event is created, existing events are untouched, and the pasted text stays in the box so they can add
the details and run it again.
Three acceptance criteria

Use a future date when replaying the October examples after the events have passed.
[Approval and reopening (1), invalid fields (2) and overlap confirmation (3)](../tests/test_review.py)
use isolated records. [Draft checks (2)](../tests/test_drafting.py) cover absent date and time.
[Room lookup (3)](../tests/test_queries.py) covers matching dates and locations.
[Review form failure (2)](../tests/page-smoke.cjs) verifies that the original
announcement survives and saving stays disabled until both fields are supplied.

1 Given the Kind and SIG lists are loaded and no saved event is at POST 318 on 2026-10-22, when
the officer pastes sample input 1 and approves the draft, then an event is saved (title Resume
Review Day, 2026-10-22 17:00–19:00, POST 318, kind Networking as confirmed), linked to its
announcement, and still listed after a restart.
2 Given an announcement with no date or time (sample input 3), when extraction runs, then the app
flags the date and time as missing, does not guess them, and creates no event.
3 Given Resume Review Day at POST 318 on 2026-10-22 from 17:00 to 19:00, sample input 7
at 18:00 with no end time triggers a potential conflict even for “POST318”. Show the saved
title and 17:00 start, require confirmation and leave the existing event unchanged. Entering
18:30 as the end changes the warning to a confirmed overlap. Moving the session to
19:00–20:00 clears the warning.
Outside version one
• Submitting events into the ACM site automatically (needs API or database access I do not have
yet).
• Flyer image upload, OCR or vision reading, and image compression and WebP conversion.
• Multiple events in one announcement, batch input, recurring events and overnight or multi-day events.
• Choosing style examples by semantic similarity. Only the evaluation uses examples.
Open questions
Decisions to make
• Resolved: location matching will be done in code for version one: uppercase, remove spaces and
punctuation (“POST 318” becomes “POST318”), then match against the known rooms list. A
location not on the list is kept as written, compared by its normalized text, and shown with a notice.
• How many style examples help without hurting accuracy (one or two), and whether to take them
from the same kind or from the same SIG.
Technical details I will learn later
• Whether semantic retrieval could improve the choice of writing examples.
• Whether the ACM site has an API (ask whoever maintains it), and whether the gateway model
accepts images for a later flyer feature.
Next investigation
The first controlled evaluation uses 15 fixed synthetic cases in Pydantic Evals.
Compare the original draft prompt with a version adding up to two descriptions
from the sample event library. Use the same model and inputs, check selected
fields exactly and judge description fidelity and usability. Compare a subset
with human ratings. The [evaluation report](EVALUATIONS.md) describes the comparison
with public ACM event patterns and five longer synthetic posts.
Keep examples out of the public prompt pending evidence of benefit. Use Logfire
to inspect agent calls with message content disabled. Pytest keeps synthetic
failure scenarios out of the hosted dashboard by disabling trace export.
Biggest uncertainty: how reliably the model extracts correct fields, especially dates, times, and kind,
without inventing values. I will run the 8 sample inputs, plus 5 or more real public ACM
announcements with personal details removed, through the course model and record each field as
correct, missing, or wrong. If dates or kinds are unreliable, I will narrow version one to explicit dates
and require the officer to confirm every date and kind.
A second check, on the new style examples: for 5 of the announcements, generate the description
with and without past descriptions in the prompt, and compare them for sound and ACM wording, and
check that no fact from an example leaked into the new description. If leaks show up, I will drop the
examples or tighten the prompt.
A third small check: ask whoever maintains the ACM site whether an API exists, which decides
whether pushing events into the site is a realistic later step.
