# GNOSIS layout and information redesign (December 2026)

Scope: every page of the test version (dev). Functions, data, routes and
sign-in stay as they are; what changes is how pages are organised, composed
and worded. Black and white, dark first.

## 1. Audit: what is there now

| Page (route) | What it does | Problems found |
|---|---|---|
| Sign-in (setup) | language, Google, email/password, reset | a small form floating in a blank screen; no statement of what GNOSIS is |
| First-time setup (setup) | identity → goal/subjects → directions → purpose → confirm → first win | good flow; subject tiles fine; copy long in places |
| Home `/` | today's subject, lessons (read → practice → check), review/practice prompts, milestones, last-week review, unit gate, done state, chat | one narrow 720–900px column; the date heading repeats the sidebar; 6 small text links in a row; the day's lesson is not the strongest thing on the page |
| Left sidebar (every page) | date, today's subject, % done, book | repeats Home on every page; takes a column on desktop; carries no actions |
| Practice `/practice` (tabs: Practice, Review cards, Collection) | weak-idea practice, spaced review, card library with search/filter/pause/delete | long explanatory paragraphs above each tab |
| Reading `/reading` | 14-day book plan, bookshelf | fine; empty state is a paragraph |
| Record `/records` (History / Your week) | stats row, milestones, calendar + day / sessions / subjects | six equal small numbers; calendar and detail cramped; "Your week" hidden in a tab |
| Goals & Settings `/settings` | language, subjects (stage), goals, day order, pace, starting level, reminders, reading plan | settings and planning mixed in one long column |
| Courses `/courses` | your courses + more subjects + browse (math) | a text list; no sense of the disciplines |
| Subject `/subject` | a subject's world: object, kicker, facts, sections | strongest page visually; disconnected from the map |
| Learning map `/course` | progress, mastery counts, next lesson, units with lessons, unit checks, capstone, diagnostic | the path is a list; stages and "you are here" are weak; many small links |
| Unit check `/unit`, Where to start `/start`, Capstone `/capstone` | assessments | each styled ad hoc |
| Math curriculum `/math` | browse the 0→research curriculum | long list |
| Account `/account` | profile, identity, plan, invites, insights (admin), data export/delete | settings-like; nothing about her learning |
| Menu (popover) | every page grouped Learn / Practice / Progress / You | two navigations (bar + menu) listing the same pages |
| Redirects | `/path` → settings, `/week` → records, `/skills` → course | keep |

Missing (Research & Development): research projects, an assessments
overview, certificates, portfolio.

## 2. Information architecture

Top bar: **GNOSIS** (Today) · **Discover** · **My Learning** · **Research** · Search · account.
Each area opens a short panel: page name and one line of metadata.

| Area | Item | Page |
|---|---|---|
| Discover | Subjects | `/courses` (rebuilt as Discover) |
| | Topics | `/courses?view=topics` (every subject's units, filterable) |
| | Learning paths | `/course` (a subject's map) and `/math` |
| My Learning | Today | `/` |
| | Learning plan | `/settings` (renamed "Plan") |
| | My courses | `/courses` "Yours" section |
| | Practice & review | `/practice` |
| | Reading | `/reading` (when on) |
| | Progress & history | `/records` |
| | Knowledge map | `/course` mastery view |
| Research | Projects | `/research` (new) |
| | Assessments | `/assessments` (new) |
| | Certificates | `/certificates` (new) |
| | Portfolio | `/portfolio` (new) |
| (account) | Profile | `/account` (her learning, certificates and work first; settings after) |

The sidebar is removed; today's progress becomes compact metadata in the
bar ("Today 1/3"). Old routes keep working.

## 3. Layout system

One set of tokens (type scale, 8px spacing, hairline rule, radii 0/6/8),
six compositions, chosen per page by a marker (`layout.page(kind)`):

- **Editorial** (Home, Discover intro, Subject): wide 1200px measure, oversized serif statement, asymmetric 7/5 split.
- **Grid** (Discover, Portfolio, Certificates): asymmetric tiles of uneven size, hairline-separated, no boxes.
- **Workspace** (Plan, Research, Practice): a narrow left index of sections + a working column.
- **Reading** (lesson, reading plan): 680px measure, larger body type, quiet chrome.
- **Flow** (learning map, setup): a vertical timeline, stage numbers, you-are-here marker.
- **Data** (Record, Assessments, Profile): oversized numbers, a calendar heat strip, bar rows.

## 4. Content rules applied

One idea per section; headings of 1–3 words; explanatory paragraphs moved
into "About this" disclosures; repeated facts removed (date, subject name
shown once per page); secondary facts as small metadata lines.

## 5. New Research & Development features (no database schema change)

Stored in the existing per-person `learner_prefs` JSON row (like capstones), so
no new table and nothing touches existing progress:
- **Projects**: title, question, status (idea / active / done), notes log, linked subjects, published flag.
- **Assessments**: read-only overview of quizzes, unit checks, placement and capstones from existing data.
- **Certificates**: derived: a unit passed, a course finished, a capstone passed. Nothing stored.
- **Portfolio**: published projects and submitted capstones.
