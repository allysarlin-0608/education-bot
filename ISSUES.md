# GNOSIS — issue log (audit, October 2026)

One line per issue in the table; details below. Severity: P0 crash / data
loss / security / blocked flow · P1 wrong behaviour or content · P2 visual,
accessibility, architecture, performance · P3 polish. Earlier issues
(BUG-001 … BUG-030) are in BUGLOG.md.

| ID | Sev | Area | Issue | Status |
|---|---|---|---|---|
| ISS-001 | P0 | Deploy / architecture | Course map crash (`ui.open_course`): new pages ran on an old module after an update (BUG-030), and nothing checked before a push | fixed |
| ISS-002 | P2 | Code | `coach/place.py` had an invalid escape (`\/`) in a string: a warning now, an error in a later Python | fixed |
| ISS-003 | P1 | Today / Progress numbers | Only opening Today counted the day as "studied" when a lesson was carried over from the day before | fixed |
| ISS-004 | P2 | Security | Backup uploads could be up to 200 MB (Streamlit's default) | fixed |
| ISS-005 | P1 | Settings / Today | Adding a subject mid-day shifted the turns and swapped today's subject after the day had started | fixed |
| ISS-006 | P2 | Visual system | Lines, corners and surfaces had no global rule: 13 border values (0.5px and 1px mixed, the input edge used for dividers), 24 corner radii, shadows on surfaces that don't float | fixed |
| ISS-007 | P1 | Review | A new lesson's missed questions came back weeks late (taken for a lesson from before review) | fixed |
| ISS-008 | P1 | Review | Cards she deleted came back after a save (no cards left was read as "never had any") | fixed |
| ISS-009 | P1 | Data (local mode) | A save from an older tab wrote its whole log, wiping another tab's work | fixed |
| ISS-010 | P1 | Data / two devices | A carried-over lesson's day was saved from this session's old copy | fixed |
| ISS-011 | P1 | Settings / Progress | After a pace change mid-day, Today said the day was done and Progress never agreed | fixed |
| ISS-012 | P1 | Progress numbers | On a reading day, Days completed / the calendar / the month line disagreed, and a check-in counted as a lesson | fixed |
| ISS-013 | P2 | Today / Progress | A lesson that failed to start left the day counted as studied until a reload | fixed |
| ISS-014 | P2 | AI allowance | Streamed replies were counted at their maximum (~5,000 tokens) instead of what they used | fixed |
| ISS-015 | P2 | Performance | Settings gathered all her data (5 requests) on every click | fixed |
| ISS-016 | P2 | AI / reliability | The longest lesson prompt was 14 tokens from the request limit (an uncaught error past it) | fixed |
| ISS-017 | P2 | Tests | The page smoke test never loaded its seeded history (the log path was fixed at import) | fixed |
| ISS-018 | P2 | Wording | A subject's count read "of 3,000 overall" on Progress but "of 260 written so far" elsewhere | fixed |
| ISS-019 | P1 | Settings / data | "Download my data" failed when signed in (my ISS-015 fix ran the export where no one is signed in) | fixed |
| ISS-020 | P2 | Data (local mode) | A damaged local file was read as empty, and the next save kept only one entry | fixed |
| ISS-021 | P2 | Data / two devices | The quiz sheet saved a carried lesson's day from an old copy, undoing review grades made elsewhere | fixed |
| ISS-022 | P2 | Today / Progress | A question or quiz that failed (or a lesson cut off) left an unsaved day counted as studied | fixed |
| ISS-023 | P2 | Sidebar | The sidebar and bar could show an older count than Today on the same screen | fixed |
| ISS-024 | P1 | Data | Work a save failed on (a lesson written, a quiz passed) was replaced by the older stored day on the next run | fixed |
| ISS-025 | P2 | Data / two tabs | The quiz sheet (today's day) and Progress → Save my thoughts wrote an old copy of the whole day | fixed |
| ISS-026 | P2 | Settings | A data download gathered earlier stayed until saved, out of date | fixed |
| ISS-027 | P2 | Data (local mode) | A log file of the wrong shape crashed every page; settings files shared one temporary file | fixed |
| ISS-028 | P2 | Review | Cards made by a quiz submitted after midnight were dropped by the save | fixed |
| ISS-029 | P2 | Today / Progress | Saving empty thoughts made a day (Days studied +1, today's subject fixed) | fixed |
| ISS-030 | P2 | Progress | Progress and its backup showed this session's copy of the record, older than another device's saves | fixed |
| ISS-031 | P2 | Data / backup | A brief failure reading books on arriving at Progress emptied them (and a backup made then had none) | fixed |
| ISS-032 | P2 | Review | A card deleted in one tab came back when another tab saved the day | fixed |
| ISS-033 | P2 | Progress / cost | The record was re-read after the bar was drawn (different numbers), and twice when a session began on Progress | fixed |
| ISS-034 | P1 | Visual / iPad | Text ran into the text and buttons under it (Review → Collection cards; a course map unit's heading over its caption), worst on iPad Safari | fixed |
| ISS-035 | P2 | Tests | The iPad-landscape tests (1180) ran as a desktop with a mouse, and nothing checked for text drawn over text | fixed |
| ISS-036 | P1 | Settings / Setup on iPad | The subject list scrolled in a thin strip under the fixed subject picture on a wide, short screen (iPad on its side) | fixed |
| ISS-037 | P2 | Accessibility | The page's scrolling area showed no focus ring from the keyboard (hidden from the check by shadows inside it) | fixed |
| ISS-111 | P2 | Layout / IA | Pages were one narrow column with the same parts everywhere; a sidebar repeated Home on every page; two navigations listed the same pages; research, assessments, certificates and portfolio did not exist | fixed (December 2026 redesign, docs/design/REDESIGN_2026-12.md) |

## Details

### ISS-001 (P0) — Course map crash, and why nothing caught it
- **Where:** Today → Course map, Progress → Subjects → Course map (test site)
- **Reproduce:** a minimal Streamlit app: import a module at server start, change it and a page while no one is connected, open the page → `AttributeError` (scratch reproduction, then the same with the fix → the new code runs)
- **Root cause:** Streamlit re-reads page files every run but keeps imported modules; it reloads them only for sessions open when the files change. An update that arrived while no one was on the site gave new pages on the old `coach.ui`. The code in the repository was complete.
- **System cause:** nothing ran before a push that would fail on a page calling a name its module lacks, or on a button that crashes.
- **Fix:** `coach.freshen()` at the top of every run reloads every app module when any file is newer (BUG-030). Safeguards: `tests/test_references.py` checks every `module.name` the app uses exists; `tests/test_pages_smoke.py` loads every page in its main states and presses every way into the course map (and is shown to fail on the BUG-030 state); `tools/check.sh` runs them with every unit test before each push (`.githooks/pre-push`) and on GitHub (`.github/workflows/check.yml`).
- **Verified:** `tests/test_pages_smoke.py::test_the_smoke_would_have_caught_the_course_map_crash`; `tests/test_freshen.py`; e2e `test_course.py::test_every_way_in_on_every_device` at 390/820/1180/1440.
- **Siblings:** the reference check over every app file found no other missing name.

### ISS-002 (P2) — Invalid escape in a JavaScript regex inside Python
- **Where:** `coach/place.py` (the review dot's link match)
- **Root cause:** a JS regex `/\/review\/?$/` written inside a normal Python string
- **Fix:** a plain path comparison; `tests/test_references.py::test_no_file_relies_on_something_python_is_retiring` compiles every app file with warnings as errors

### ISS-003 (P1) — Opening Today made it a "day studied"
- **Where:** Progress → Days studied (and the calendar) after opening Today with a lesson carried over from an earlier day
- **Reproduce:** a learner's last lesson not passed; next day only open Today → Days studied grows by one (e2e: 11 instead of 10)
- **Root cause:** the page drew its quiz section from `day_entry()`, which creates today's entry in the record; with a carried lesson the page reaches that line on load, so viewing alone created the day
- **Fix:** the page draws from `shown_entry()` (the stored entry or the planned day, never added to the record); only actions call `day_entry()` (saving thoughts now too)
- **Verified:** `tests/e2e/test_personas.py` (day 10 and two weeks away: Days studied 10, streaks 10 / 0); Today and multi-day suites green

### ISS-004 (P2) — Backup uploads were limited only by Streamlit's 200 MB default
- **Fix:** `server.maxUploadSize = 20` (a year of lessons is about 2 MB)

### ISS-005 (P1) — Adding a subject swapped the day she had started
- **Where:** Settings → Subjects (add one) → Today
- **Reproduce:** two subjects, day 3 (philosophy's turn), pass a lesson, add a third subject → Today shows Fashion, a second subject the same day
- **Root cause:** the day's subject was computed from the settings alone (`days since setup % number of subjects`), so any change to the list moved every day, today included
- **Fix:** `settings.topic_for` takes the record: a day already started keeps the subject she started, if it is still one of hers; the new turns apply from the next day. Every page reads the subject through `ui.topic_for`, the one caller.
- **Verified:** `tests/test_settings.py::test_a_day_already_started_keeps_its_subject_when_one_is_added` (fails before the fix)

### ISS-006 (P2) — No global rule for lines, corners and surfaces
- **Root cause:** each page added its own border (0.5px or 1px, `--hair`, `--field-edge`, `--bk-sep` or a literal colour) and radius (10 to 28px), so the same kind of line looked different across pages and dividers used the input-edge colour
- **Fix (one rule, in `coach/style.py` `:root`, documented in ARCHITECTURE.md):** three line levels, all 1px — `--line-1` structural, `--line-2` secondary, `--line-3` interactive; `--surface` a tint with no shadow for quiet surfaces (day detail, the reader, the shelf); corners on one scale (12 controls / 16 surfaces / 20 floating / pill for segmented controls). Every 0.5px line and literal border colour is now a token; the old names (`--hair`, `--field-edge`) point at the new levels.
- **Verified:** screenshots at 390 / 820 / 1180 / 1440 light and dark; contrast and keyboard checks; visual baselines updated after review

### ISS-007 … ISS-018 — found by the independent review (a separate agent, fresh eyes)
Each one reproduced (the regression test fails before the fix, passes after) and fixed at its cause:
- **ISS-007 / ISS-008:** whether a lesson is "from before review" was read from a missing `cards` key, which both a new lesson and a lesson with every card deleted also had (an empty list was dropped on load). New lessons now carry `cards: []` from the start (`curriculum.new_slot`), and an empty list is kept on load. Tests: `test_review.py::test_a_new_lessons_missed_questions_come_back_tomorrow_whatever_came_before`, `::test_cards_she_deleted_stay_deleted_after_a_save`.
- **ISS-009:** the file store now writes one entry / one book into what is stored, like the database does. Test: `test_storage.py::test_file_store_keeps_what_another_tab_saved`.
- **ISS-010:** Today refreshes the day each carried lesson began, not only today. Test: `test_pages_smoke.py::test_a_carried_lesson_is_read_fresh_from_the_day_it_began`.
- **ISS-011:** changing the pace refits and saves today's started day (`ui.refit_today`), so every page reads the same stored day. Test: `test_pages_smoke.py::test_a_new_pace_reshapes_the_day_already_started_everywhere`.
- **ISS-012:** one definition of a completed day (every entry that day completed) and of lessons passed (`core.lessons_in`; a reading check-in is not a lesson), used by the figure, the calendar and the month line. Test: `test_history.py::test_a_day_with_reading_reads_the_same_in_every_figure`.
- **ISS-013:** a failed Start removes the day it had just made in memory. Test: `test_pages_smoke.py::test_a_lesson_that_couldnt_be_written_leaves_no_day_behind`.
- **ISS-014:** a streamed reply is counted when it ends, with Groq's reported usage (the estimate only when none comes). Test: `test_llm.py::test_a_streamed_reply_counts_what_it_used_not_its_ceiling`.
- **ISS-015:** the data download is gathered when pressed (Streamlit's deferred download).
- **ISS-016:** shorter clips on the history lines; a test builds the worst case for every subject and requires 150 tokens of room. Test: `test_coach_core.py::test_the_longest_lesson_prompt_fits_the_request_with_room`.
- **ISS-017:** `FileStore` reads `COACH_LOG_PATH` when it is made; the smoke test asserts the history it seeded is loaded.
- **ISS-018:** Progress → Subjects uses "N of M written so far", as the subject page does.

### ISS-019 … ISS-023 — found by the second independent review
- **ISS-019 (P1, a regression from ISS-015):** Streamlit's deferred download runs on a separate thread, where nobody is signed in, so the export failed. The export is now gathered in the page run when she presses Download my data, then saved with a second press (no export on other clicks). e2e: `test_privacy.py`, `test_settings.py::test_download_my_data_is_only_mine` updated to the two presses.
- **ISS-020:** saving into a file that can't be read now stops with an error and leaves the file as it is; saves to the local file take a lock and each write has its own temporary file. Test: `test_storage.py::test_a_file_that_cant_be_read_is_never_saved_over`.
- **ISS-021:** a carried lesson's day is saved by writing this page's copy of that lesson into the day as stored now; stored review cards win, only cards made today are added (`curriculum.merge_carried`). Test: `test_curriculum.py::test_a_carried_lesson_saved_from_an_old_copy_keeps_what_another_device_did`.
- **ISS-022 (generalises ISS-013):** one rule in `ui.refresh_entry`: a copy of a day that was never saved and has nothing done in it (`curriculum.worked_on`) is dropped, whichever action made it. Test: `test_pages_smoke.py::test_a_day_made_by_a_question_that_got_no_reply_is_dropped`.
- **ISS-023:** today's day is re-read once at the start of every run (gnosis.py), before the bar, the sidebar and the page.
- **Decided, not changed:** a day with only a reading check-in counts as completed (reading counts like any subject, as designed); if a lesson is also started that day, the day is completed when that lesson's day is.

### ISS-024 … ISS-027 — found by the third independent review
- **System cause (ISS-010, -021, -025):** a save wrote this session's whole copy of a day, and that copy can be old (another tab or device, a fragment that doesn't re-read). **One rule now, for every lesson save:** the day is written into what is stored now (`ui.save_day` → `curriculum.merge_day`); a lesson's stored copy wins when it has got further (`curriculum.progress_of`: passed, quiz attempts, quiz, written, questions), so progress is never undone; stored review cards win, this page only adds today's new ones; the day's other fields stay as stored except what the page changed (her thoughts). Tests: `test_curriculum.py::test_a_save_from_an_old_copy_never_undoes_a_pass_made_elsewhere`, `::test_thoughts_saved_from_progress_keep_what_was_saved_since`.
- **ISS-024:** a failed save marks the day unsaved; the re-read at the start of a run leaves an unsaved day as it is until a save succeeds. Test: `test_pages_smoke.py::test_work_a_save_failed_on_is_kept_until_it_is_saved` (fails without the guard).
- **ISS-026:** the gathered download is dropped when she leaves the page.
- **ISS-027:** reading a damaged log (not JSON, the wrong shape, not text) is a `StorageError` with a clear message, never a crash, and nothing is written over it; every local JSON file is written through one writer (`core.write_json`: its own temporary file, swapped in whole). Test: `test_storage.py::test_a_damaged_file_is_a_clear_error_not_a_crash`.

### ISS-028 … ISS-030 — found by the fourth independent review
- **ISS-028:** a merge kept the page's new cards only if dated "today" by the clock; a quiz opened before midnight and submitted after it made cards dated the day before. Cards are now compared with the day the page was opened (`page_day`), and a day a save failed on keeps every card the store doesn't have. Test: `test_curriculum.py::test_cards_made_by_a_quiz_submitted_after_midnight_are_kept`.
- **ISS-029:** Save my thoughts with nothing written and no day yet saves nothing. Test: `test_pages_smoke.py::test_saving_empty_thoughts_makes_no_day` (fails without the guard).
- **ISS-030:** arriving at Progress re-reads the whole record (`ui.refresh_log`, keeping days a save failed on). Test: `test_pages_smoke.py::test_progress_shows_what_another_device_saved_since` (fails without it).
- **Doc:** ARCHITECTURE.md now says a reading check-in counts as a streak day, as the code always did.

### ISS-031 … ISS-033 — found by the fifth independent review
- **ISS-031:** books that couldn't be read (`books_error`) are kept as this session holds them, never replaced by an empty list. Test: `test_pages_smoke.py::test_books_that_couldnt_be_read_are_not_taken_for_none` (fails without it).
- **ISS-032:** deleting a card notes its id on its lesson (`removed`, kept through saves and backups); a merge never brings back a card noted there. Test: `test_curriculum.py::test_a_card_deleted_in_another_tab_isnt_brought_back_by_a_merge`.
- **ISS-033:** the arrival re-read is done in gnosis.py before the bar and sidebar, and skipped when the record was loaded in the same run.

### ISS-034 — Text on top of text (reported on the iPad, Review → Collection)
- **Root cause:** Streamlit pulls every text block up by -1rem, to cancel a paragraph's own bottom margin. GNOSIS removes those margins (headings and paragraphs carry none), so the pull put the next line onto the text above it; Safari's slightly taller lines made it an overlap you could see. Separately, a collection card was three blocks stacked 4px apart.
- **Fix:** one global rule (`coach/style.py`): a text block keeps its height and ends where its last line ends. The collection card is now one block of text spaced by its own type (word, a quiet source line, the answer), then its actions.
- **Siblings:** the new check found the course map's unit heading over its "Lessons 1–5 · …" line; fixed by the same rule.
- **Safeguard (ISS-035):** every screenshot in `tests/e2e/test_screens.py` now fails on any two pieces of text whose boxes overlap, and the tests treat iPad landscape (1180) as a touch screen, as hers is.

### ISS-036 — The subject list squeezed under the subject picture (reported on the iPad)
- **Root cause:** the subject picture stays at the top while the list scrolls (sticky) and was sized for a tall screen (64-76% of the height, at least 460px); an iPad on its side is wide but short, so the list had a strip at the bottom. The list's rows reach 8px past the picture, so the mark of the subject in focus also showed beside the picture.
- **Fix:** a wide but short screen gets a picture a little under half the height (name and words kept, meta and credit lines give way); the picture's layer covers the list's full width; a breath under its links. Same in setup (onboarding), which shares it.
- **Verified:** screenshots at 1000×620 (iPad landscape), 1180×820 and 1440×900.

### ISS-037 — No focus ring on the page area
- The page's scrolling area takes the keyboard; it had no ring. The check passed before only because a shadow inside the area counted as a ring; with shadows gone the check saw it. It now has its own ring.

### ISS-038 … ISS-040 — found by the sixth independent review
- **ISS-038:** the settings (pace, subjects, levels) were read once per session, so a change made in another tab or device didn't reach this one until sign-in. They are re-read at the start of every run (`ui.refresh_settings`, gnosis.py). Test: `test_pages_smoke.py::test_settings_changed_in_another_tab_reach_this_one` (fails without it).
- **ISS-039:** the first lesson's kickoff saved this session's whole copy of the day, the one save left that didn't merge into what is stored. It now saves through `ui.save_day` like every other lesson save.
- **ISS-040:** a book whose stored or imported date wasn't a date (e.g. "soon") made Today and the reading shelf fail. A date that isn't one becomes the new book's (or none); a check-in's date likewise. Test: `test_books.py::test_a_book_with_a_date_that_isnt_one_still_opens` (fails without it).

### ISS-041 … ISS-043 — found while building Phase 1 (goals)
- **ISS-041:** her goals were held per thread, set at the start of each page run; a button's action (callback) runs before that, in a new thread, and saw none (Pause crashed). Goals are now read from the session running now (`catalog.bind` in `ui.py`). Test: `test_goal_pages.py::test_pausing_and_resuming_a_goal` (fails without it).
- **ISS-042:** every lesson on the public site was written for the personal app's learner (her name, age and plans). The public site now uses a general learner profile and her own goal and reasons; the personal app's prompt is unchanged. Tests: `test_goals.py::test_the_personal_app_prompt_is_unchanged`, `::test_a_goal_lesson_is_taught_from_her_words_with_sources`.
- **ISS-043:** a backup or account download from Supabase didn't include her own usage counts. It now does (`usage_events`).

### ISS-044 … ISS-049 — found by the independent review of Phase 1
- **ISS-044:** the New goal page and the setup saved her draft onto this tab's copy of her settings, undoing a change made in another tab (a subject, the pace, a goal). They now save onto the row as stored now. Test: `test_goal_pages.py::test_the_goal_page_saves_onto_what_another_tab_changed`.
- **ISS-045:** when her goals couldn't be read (a database hiccup), they dropped out of her turns: the next Settings change saved them away, and a goal-only learner got a lesson she never chose. Goals that couldn't be read are kept in her turns, she is told, and Today waits instead of teaching something else. Tests: `test_goals.py::test_goals_that_couldnt_be_read_stay_in_her_turns`, `test_goal_pages.py::test_a_goal_that_couldnt_be_read_is_never_replaced_by_another_lesson`.
- **ISS-046:** a path she cut below four lessons vanished from her draft, and Design my path then did nothing. A path she adjusts may go down to one lesson (the AI's must have four), and a path let go of is designed again. Tests: `test_goals.py::test_a_path_she_takes_down_to_one_lesson_is_still_hers`, `::test_a_path_let_go_of_is_designed_again_for_the_same_words`.
- **ISS-047:** a setup left half-way before goals existed reopened on another step (the steps were renumbered). Old drafts map to the same step. Test: `test_goals.py::test_a_setup_draft_from_before_goals_opens_on_the_same_step`.
- **ISS-048:** a usage count took its date from the browser, so the numbers could be skewed. The database now dates it (`add_usage_event(p_event)`); the goal form isn't offered while goals can't be saved (no AI call for nothing).
- **ISS-049:** the weekly lessons average rounded halves differently in the app and in the database (2.25). Both round halves up now. Test: `test_goals.py::test_the_weekly_average_rounds_as_the_database_does`.

### ISS-050 … ISS-054 — found by the engineering review (see docs/ENGINEERING_REVIEW.md)
- **ISS-050:** six separate clocks; the test clock left books and goals on the real date. One clock (`coach/clock.py`). Test: `test_clock.py`.
- **ISS-051:** a database blip failed a read outright; a slow database was waited on twice. Reads retried once on connection failure or 502/503/504 only; 3 s / 10 s timeouts. Tests: `test_storage.py`.
- **ISS-052:** a code reload mid-run could turn a handled database error into a traceback. `coach/errors.py`. Test: `test_reload_errors.py`.
- **ISS-053:** local file store: two saves at once could lose a settings row; a damaged settings or table file was taken for empty and overwritten. Locked and refused. Tests: `test_storage.py`.
- **ISS-054:** a malformed secrets file was silent; sign-in reads and the password gate swallowed every exception. Logged / narrowed. Tests: `test_appconfig.py`.

### ISS-055 — open: a quiz answer list closing at once (test browser, phone width)
- In one long phone-width test (a learner back after a break, on a light day), the third "match" list in a quiz opened and closed again within half a second; the box lost focus, with no rerun or scroll. A second tap opens it. Seen only in the test browser's touch emulation; every other phone-width quiz test passes. The test helper taps again once (tests/e2e/flows.py). **To check on a real iPhone/iPad in Safari** before inviting users.

### ISS-056 … ISS-060 — found while building and testing Phase 3 (all fixed, with tests)
- **ISS-056 (P1):** an idea that had faded jumped from "learning" to "mastered" in one practice set (several pieces of evidence on one day). A day's evidence of one kind now counts as one piece, and an idea climbs at most one level a day. Tests: `test_mastery.py::test_it_climbs_one_level_a_day_and_a_days_cards_count_as_one`, `e2e/test_mastery.py`.
- **ISS-057 (P1):** the last exercise of a practice set went straight to the summary, so its feedback was never shown. The summary now waits for "See how it went". Test: `e2e/test_mastery.py`.
- **ISS-058 (P1):** "Another set" showed Start, but pressing it showed the old summary again (the request was forgotten on the first redraw). Kept until the new set is made. Test: `test_mastery_pages.py::test_a_whole_practice_set_then_the_next_one`.
- **ISS-059 (P2):** a blank answered with the word before the gap ("our opinions" for "our ____") was marked wrong. The words around the gap are ignored. Test: `test_practice.py`.
- **ISS-060 (P3, tests only):** a sign-in test could fail about once in a few hundred runs: its fake token "r1" could appear by chance in the random key it checks. The fake token is now distinctive. Test: `test_signin.py`.


### ISS-061 — found: "Start learning" did nothing for a goal + three subjects (fix: supabase/fix_subjects_limit.sql + the message beside the button)
- Seen in the browser test of the site on our own backend (`tests/e2e/test_api_mode.py`): on the first run, right after the page loaded, "Get started" was pressed and the page stayed on Welcome. The next three runs passed, and the same step run on its own passes every time. The learner reported the same symptom on the test site with "Start learning" (Supabase mode) after a progress reset.
- Common factor: a button with a callback, pressed while the page is still finishing its first run (several database calls at sign-in). To find: reproduce with a slowed store (delay every call) and a press during the first run; then make setup's buttons safe to press early (e.g. disabled until the page has finished, or the step read from the stored draft on every run).
- **Root cause (found):** the settings table in Supabase still allowed at most 3 entries in `subjects` (supabase/user_settings.sql, from before goals). Since Phase 1 a goal counts there too, so her own goal + 3 subjects (4) was refused by the database. The app said so, but in the page's error line at the top, out of sight of the button she had pressed. The test database (fake Supabase) didn't enforce that check, so no test saw it.
- **Fix:** `supabase/fix_subjects_limit.sql` (the limit becomes 8: 3 subjects + up to 5 goals; no row changed); the setup now says why beside "Start learning" if a save fails; the fake database enforces the same check (FAKE_SUBJECTS_LIMIT=3 reproduces the old database). Test: `tests/e2e/test_goals.py::test_a_goal_added_to_three_subjects_is_saved` (fails with the old limit, passes with the new). Our own backend (backend/) has no such limit.
- The one stuck "Get started" in the API-mode browser test (3 of 4 runs passed) is a different, unexplained case; kept open under this number until seen again.


### ISS-062 … ISS-071 — second round of testing the site structure (all fixed, with tests)
- **ISS-062 (P1) A subject she never chose on Today ("Jewelry & Craft").** Root cause: when her settings named a goal that this browser session's records didn't have yet (made in another tab, or the setup finished while a setup page was still open), the goal dropped out of her turns; an empty list of turns fell back to the old fixed weekday schedule (Friday: jewelry). Fix: `ui.sync_goals()` re-reads her records when the settings name a goal the session lacks; a set-up account with nothing to learn goes to the setup instead of any fixed subject (`gnosis.py`). Test: `test_state_and_content.py::test_a_goal_the_session_hasnt_loaded_is_loaded_not_replaced`.
- **ISS-063 (P1) A click left on a finished setup wrote the setup draft back onto the account.** Root cause: `setup.put` saved the draft without checking that the setup was still unfinished, so a "Change …" press racing Start learning (or from another tab) mixed old answers into a finished account. Fix: a finished setup is never given a draft again. Test: `test_a_click_left_on_a_finished_setup_saves_no_draft`.
- **ISS-064 (P1) "Add a goal" opened her existing path.** Root cause: the New goal page and the setup share one draft (`user_settings.onboarding`); the draft left by ISS-063 held her saved path. Fix: Add a goal (and Cancel) clear the goal draft (`ui.clear_goal_draft`); a draft holding an already-saved goal is cleared on arrival; the same goal (id or title) can't be added twice. Test: `test_add_a_goal_starts_fresh_and_a_goal_is_never_added_twice`.
- **ISS-065 (P2) Changes from the final review.** "Change subjects or goal" went to the subjects; a goal now has its own "Change your goal", and every change offers "Back to final review" (the draft's `back_to`). Test: `test_every_change_on_the_final_review_goes_to_its_step_and_back`.
- **ISS-066 (P2) Skipped parts couldn't come back one at a time.** Fix: what she set aside is worked out from the designed path (`paths.set_aside`), listed under the path, each with Bring back (`paths.bring_back`); a gentle note when she puts a part before one it builds on (`paths.order_note`).
- **ISS-067 (P1, all pages) Buttons read as just "button".** Root cause: Streamlit writes `aria-label=""` on every button given no label of its own, which hides its words from screen readers. Fix: the page script removes empty aria-labels on every redraw (`coach/motion.py`). Test: `tests/e2e/test_a11y.py::test_every_button_has_a_name_on_every_page`.
- **ISS-068 (P2) Sources that couldn't be checked.** The goal lessons were told to name sources "(Source: …)"; a name the model writes can be made up. Fix: no sources in the text (stripped from old lessons too); each lesson links to Wikipedia and Britannica searches for it, built by the app (no AI cost); the setup's promise says so.
- **ISS-069 (P2) Diagrams with run-together labels and wrong structure.** Fix: every node without a label gets readable words (CapitalGains → Capital gains), any script; a diagram with one box or more than 12 is left out; the lesson rules say "types of A" go under A and arrows only where the relation holds.
- **ISS-070 (P2) Plans and "Price not set yet" visible.** Fix: `plans.SHOWN` (off): no plan or price step, row or Account section; everyone has every feature, as before.
- **ISS-071 (P2) Goals in Chinese, Japanese or Korean were "too short".** Root cause: the length check counted letters; 我想學吉他 is a whole goal in five characters. Fix: such characters count as words; the path is written in English whatever the goal's language.
- Also: phone navigation in words (Home, Review, Menu; the rest in the Menu, by name); subjects not chosen show only "Add" and "See what it covers"; beginner paths start the way beginners start (a tuner app before tuning by ear); lesson tasks sized to her level; the quiz checker reads the lesson and rejects questions it didn't teach (one call, as before).

### ISS-072 … ISS-080 — the polish round: every journey walked at phone, iPad and desktop widths (all fixed, with tests)
- **ISS-072 (P2) A new step or page opened halfway down.** Streamlit keeps the scroll position, so a step reached from a button at the foot of a long one (or a page from the menu) opened past its question on a phone. Fix: the page script returns to the top whenever the page or the setup's step changes (`coach/motion.py`). Test: `tests/e2e/test_journeys.py`.
- **ISS-073 (P2) "Day 1" on a subject that was day 2.** The day numbers in the subjects list counted only our subjects, not her goal before them (Learning Plan and the setup). Fix: they count every turn, goals included.
- **ISS-074 (P2) Unfinished parts visible.** The Menu listed five parts as "not available yet", Account said changing the profile "isn't available yet". Fix: the Menu holds only what works (`GNOSIS_SHOW_COMING=1` shows the rest, for a preview); the Account text says only what is true.
- **ISS-075 (P2) A goal couldn't be removed, only paused.** Fix: a paused goal has Remove, with a confirmation; it leaves her list and her turns, and the lessons she took stay in her record (status "removed": no data deleted, no schema change).
- **ISS-076 (P1) A crash would have shown a raw error.** Fix: every page runs inside a calm fallback (`ui.calm_failure`: what happened in plain words, Try again, Go to Home; the details go to the log), and `client.showErrorDetails = "none"` for anything outside a page. The tests still see real errors (`GNOSIS_RAISE_ERRORS=1`).
- **ISS-077 (P2) A second press while the app works.** Fix: while a run is in progress, the page's main buttons take no press and, after a moment, show they're waiting (CSS on Streamlit's running state): nothing is started twice, on any page.
- **ISS-078 (P3) Today's ways on were scattered.** Review and Practice sat in separate blocks with large gaps; they are one quiet list under the day's links, the lesson's Start the one main button.
- **ISS-079 (P3) Words.** "Back to Today" (the page is Home), "Reading" (the menu says Reading Plan), other courses' buttons named only by the course, "1 of 3" without what; Learning Record's empty state now says what will be there and how to start.
- **ISS-080 (P3) Learning Path's day labels pushed out of line** ("TOMORROW" on a phone). Wider label column.

### ISS-081 … ISS-083 — the new setup (who she is → what to learn → all of it or some parts → what it's for → confirm)
- **ISS-081 (product) New learners are no longer offered our seven subjects.** The setup asks who she is (skippable only by ticking that she knows what she wants), what she wants to learn (her words, or broad directions narrowed down two or three levels), shows the outline with its lessons (all of it, or ticked parts), asks what it's for (goals that fit who she is; skipped only by ticking "all of it"), and confirms. People already learning a subject of ours keep it (`settings.builtin_offered`). The path editor (depth, shorter, move, set aside) is replaced by ticking parts; pace defaults to Steady and is changed in Learning Plan; reading and placement aren't asked in the setup. One AI call per goal, as before.
- **ISS-082 (P2) A whole field ("business", "learn history") was refused as too vague.** It is now planned as an overview of its main parts; "clarify" is kept for requests that can't be understood. Test: `tests/test_goals.py::test_a_goal_is_looked_at_before_any_ai_call`.
- **ISS-083 (P1, found by the new browser tests) Coming back to a step from Confirm reset its answers.** Going to "Change the parts" and back to Confirm made it "all of it" again; the same for "Change what it's for" with her own words. Root cause: Streamlit's remembered widget value (from before she left the step) came back on the next press and was taken as a new answer. Fix: the outline's choice, its ticks and her own words are always drawn from the saved draft, and an empty value from the choice is ignored. Test: `tests/e2e/test_setup.py::test_every_step_and_what_is_saved`.

### ISS-084 … ISS-091 — the fourth round of testing (all fixed, with tests: tests/test_fourth_round.py, tests/e2e/test_header_menu.py, tests/e2e/test_setup_again.py)
- **ISS-084 (P2) "Check it yourself" searched for "Note Investing Basics for Beginners".** Root cause: in `lesson_view.render` and `render_tabs` the loop over the lesson's sections reused the name `title`, so after the loop it held the last section's heading ("Note"), not the lesson's title; the goal's name was then added to the search. Fix: the loop has its own name; the search is what the lesson teaches (`check_query`: its title without the question around it). Every lesson view (Home, course map, Learning Record, old sessions) goes through the same function.
- **ISS-085 (P2) A goal could be added twice in other words, and couldn't be removed without pausing it first.** Fix: a goal like one she has (`paths.similar`) is offered before any AI call: continue it (resumed if paused or removed) or say it's different; the very same title is never added twice. Remove is on every goal, with a confirmation saying what happens; nothing is deleted (status `removed`), its review cards and practice stop, and Removed goals → Bring back undoes it. The only thing she learns can't be removed.
- **ISS-086 (P3) The outline's counts didn't follow the ticks.** Root cause: the outline's header always showed the designed total; the chosen count was a line under the last part, out of sight. Fix: the header itself says what she chose and how many study days it takes at her pace, at every tick; the last part can't be unticked.
- **ISS-087 (P2) A second goal took over Home with no word about the first.** Fix: after adding a goal the page says when its first turn is and lists the coming days in turn; Home says today's and tomorrow's ("Change the order"); Goals & Settings → Your days moves one a day earlier or later (`settings.order_from`), and pausing a goal is how to learn one alone for a while.
- **ISS-088 (P2) "Learning Path", "Learning Plan" and "Subjects & Courses" read alike; the Menu's last group was cut off.** Fix: Courses (what she learns), Schedule (what comes when), Goals & Settings (where she changes them; "Goals" in the bar); the Menu is grouped Learn / Practice / Progress / You, and its list scrolls inside itself, capped at the screen's height (checked at 360×640 to 1440×900).
- **ISS-089 (P3) The avatar and Streamlit's ⋮ touched on a phone.** Root cause: the bar is centred on the page, and at 390px its right end ran 12px into the ⋮'s area; the avatar's circle was white on the white bar. Fix: on a phone the bar sits a little left of centre (a clear gap of about 18px), and the circle is a faint tint in light and dark.
- **ISS-090 (P2) An old quiz (and its ambiguous "put in order" question) stayed after quizzes improved.** Fix: a quiz's id carries the rules it was written under (`quiz.VERSION`); an unanswered one from older rules is written again when she starts it (attempts and best kept), one with answers started can be swapped, one she answered stays her record. A lesson carried over and not passed can be rewritten on request (one AI call; questions and progress kept). No schema change, nothing deleted.
- **ISS-091 (P1, re-verified) The setup's changes.** The old "Change subjects or goal" went Home and showed a subject never chosen (ISS-062/063); the setup has since been rebuilt. Re-verified on fresh accounts at phone and desktop widths: Back from every step and every change on the confirmation stay in the setup, never finish it, never show a subject she didn't choose (`tests/e2e/test_setup_again.py`). Added a safe way to run the setup again on an account in use (Account → Test the setup; admins on the public site, or `GNOSIS_TEST_TOOLS=1`): nothing is deleted.

### ISS-092, ISS-093 — audit stage 1 (fixed, with tests: tests/test_stage1.py, tests/test_settings.py, tests/test_accounts.py)
- **ISS-092 (P0) A goal could never come round.** Root cause: the turn was the number of calendar days since setup, modulo the number of turns (`settings.topic_for`). Someone with two goals who studied every other day met only the first one; someone studying Monday, Wednesday and Friday met them in blocks of three. Fix: the turn moves on when she studies (the one after the last one she studied; a skipped day leaves it where it was); a goal added comes right after the one she studied last; Your days keeps that one last. A day already started keeps its subject, as before. Note for people already learning: their next turn may differ once from what the old count gave; Home says which it is.
- **ISS-093 (P1) The AI allowance didn't hold while it couldn't be read.** `quota.over_limit` answered "not over" when the database didn't answer, so calls (and their cost) went through unlimited. Now no call is made and she's told to try again in a moment (`quota.blocked`). Every AI call also logs how long she waited and how it ended (`ai_call outcome=… wait_s=…`), to measure capacity before inviting more people.

### ISS-094 … ISS-096 — audit stage 2 (with tests: tests/test_search.py, tests/test_stage2.py, tests/e2e/test_reports.py)
- **ISS-094 (P1) Search found the wrong things and missed what was coming.** Root cause: `search.find` matched any substring ("art" found "start"), listed results by date only, and looked only at what she had already done. Fix: whole words (the start of a word) for languages with spaces, any match for CJK; results ranked by where the words are; goals, lessons still to come and review cards included.
- **ISS-095 (P1) No way to say a lesson or a question was wrong.** Fix: Report a problem (lesson) and Report a question (quiz results), stored in a new table (supabase/reports.sql: adds only); a reported question never becomes a review card; admins see the numbers and the latest reports (never who sent them).
- **ISS-096 (P1) The browser tests ran only by hand.** Fix: the main journeys run every night on GitHub (`.github/workflows/e2e-nightly.yml`), with the failure screenshots kept.

### ISS-097 — audit stage 3: each lesson of a goal has an objective (with tests: tests/test_objectives.py)
- **(P2) A quiz could only check what a lesson happened to say, not what it was for.** Each lesson of a new goal now has an objective, designed in the same AI call as the outline; the lesson is written to it, at least three quiz questions check it, and it shows at the top of the lesson. Measured by the share of reports "The lesson didn't teach this" (Insights → Reported problems).

### ISS-098 — audit stage 3: each thing in one place (with tests: tests/test_habit_pages.py, tests/test_setup_flow.py, tests/e2e/test_nav.py, tests/e2e/test_header_menu.py)
- **(P2) The coming days were on two pages, and the week on a page of its own.** Schedule showed the same coming days as Goals & Settings → Your days, and "where each course goes next" beside what Courses shows; Your week was a separate page from the Learning Record. Fix: the Menu no longer has Schedule or Your week. Courses says each course's next lesson; Your days (Goals & Settings) is where the order is seen and changed; the Learning Record has two tabs, History and Your week (Home's "Last week in review" opens the second). The old addresses still open where each went. No data or AI change.

### ISS-099 — audit stage 4, first step: the unit check (with tests: tests/test_unitcheck.py, tests/e2e/test_unitcheck.py)
- **(P2) Nothing showed a unit was learned as a whole.** Each lesson's quiz checks that lesson the day it is taught. Now, once every lesson of a unit is passed, a unit check of ten questions from its lessons (never one she reported; no AI call; 80% passes; retake as often as she likes). The result is kept with her record on the unit's last lesson; each lesson asked about gets evidence for the Knowledge Map, and each question missed becomes a review card. No schema change. Measure later: unit check scores against how well the unit's ideas are remembered two weeks on (Knowledge Map).

### ISS-100 — audit: did the AI keep up? (with tests: tests/test_ai_health.py, tests/e2e/test_reports.py)
- **(P2) Nothing said how often people were told the AI was busy.** The logs had a line per call (ISS-093), but nobody reads logs before inviting people. Now every busy, failed or slow (over 15 s) AI call is counted per person per day in a new table (supabase/ai_health.sql: adds only, run on the test database), and admins see the totals under Insights → AI waits, never who. No AI cost; counting never gets in her way.

### ISS-101 … ISS-105 — the fifth round of testing (with tests: tests/test_quizprep.py, tests/test_lesson_sections.py, tests/test_quiz_quality.py, tests/e2e/test_quiz_wait.py, tests/e2e/test_header_menu.py, tests/e2e/test_screens.py)
- **ISS-101 (P1) "Take the quiz" took about 75 seconds.** Root cause: a quiz is written, checked, and (when a question is flagged or missing) repaired and checked again: up to five calls in a row, started only when she pressed the button, right after the lesson's own call had used the minute's token allowance. Fix: the same calls start in the background as soon as the lesson is shown (coach/quizprep.py), so the quiz is usually ready when she has read it; pressed early, she waits only for what is left. With a slow test model: 31.6 s pressed at once, 0.4 s after reading. Same checks, same calls per quiz.
- **ISS-102 (P2) An empty "Disclaimer" section above "Check it yourself".** Root cause: the lesson view moved the disclaimer line to a footnote, leaving the heading the model gave it with nothing under it. Fix: a section with nothing in it is never shown, a disclaimer-only section is the footnote (once), and the Topic section, which only repeated the title, now shows just the lesson's level. Every lesson view goes through the same function.
- **ISS-103 (P2) A quiz contradicted its lesson, asked the same thing twice, and used a US-only fact.** Fix: writer and checker are told all three rules; plain repeats are also caught in code (no AI cost); a question she reports tells that lesson's next quiz what to avoid.
- **ISS-104 (P3) A main button not ready yet looked like an empty box** (the report's Send, Check my answers, Preparing your quiz). Root cause: its words kept the white of a ready button on a see-through background. Fix: a grey button with a hairline and grey words, in light and dark.
- **ISS-105 (P3) Small words and a dead end.** Removing a goal said "The 0 lessons you passed stay…" (now it says only what she has; also "Nobody met it" on Insights, and no "0 of 0 lessons" on a subject's page); the Menu's "Reading Plan · off" went to the top of Goals & Settings (now straight to the reading switch, with what the plan is).

### ISS-106 — the math curriculum on the site (with tests: tests/test_math_curriculum.py, tests/e2e/test_screens.py)
- **(Feature) A math curriculum, from zero to research, to browse.** The owner's curriculum file (data/math_curriculum_zh-Hant.json: 8 phases, 71 units, 7 sources) is now a page, Math Curriculum (/math), in the Menu under Learn and on Courses under "To browse". Each phase opens to its units: summary, what you'll be able to do, what to practise, the units to learn first (each opens that unit), and its sources (links, new tab); every source and its terms of use at the end. The file is checked by the unit tests (no broken prerequisite or source, no loop). No AI call, no schema change, nothing stored.

### ISS-107 — Mathematics as a subject (with tests: tests/test_math_curriculum.py, tests/test_curriculum.py, tests/e2e/test_screens.py)
- **(Feature) Learn the math curriculum day by day.** Asked for by the owner: one unit of the curriculum is one lesson group, each of its learning outcomes a short lesson with its quiz (214 lessons in 71 units, L0 to L7, in the order the prerequisites need). Lessons are written in English like every subject, told the unit's summary and practice focus, at the level of its phase. Added from the Math Curriculum page by anyone, or in Goals & Settings; its course map links to the curriculum. One subject a day as before: no extra AI cost per learner. No schema change.

### ISS-108 — the site in her language (with tests: tests/test_i18n.py, tests/test_budget.py)
- **(Feature) Every page, lesson, quiz and coach answer in the language she picks.** Asked for by the owner: the world's 15 most-spoken languages; step 1 is the framework, English and Traditional Chinese (1,286 sentences). She picks it in Goals & Settings, on the sign-in page or in the setup; until then her browser's language is used. Kept with her preferences (no schema change). Lessons are written in her language (about 90 more tokens a request, ~4%; Chinese output is about the same length as English). Lessons already written stay as they were. Not yet: built-in syllabus titles, the reading plan's chat, admin Insights. Next: the other 14 languages, right-to-left layout for Arabic and Urdu. (This replaces ISS-071's "the path is written in English": it is written in her language now.)
- **(Step 2) The other 14 languages.** Simplified Chinese, Hindi, Spanish, Arabic, French, Bengali, Portuguese, Russian, Indonesian, Urdu, German, Japanese, Marathi and Telugu: every sentence (1,286 each), checked for matching {parts} and tags. Arabic and Urdu read right to left (content and sidebar; the frame stays as it is, since flipping the whole document put the sidebar over the page on phones). The longest lesson request fits the budget in every language. Not measured yet (no AI key here): how long a lesson comes out in Hindi, Bengali, Marathi, Telugu, Urdu and Arabic, whose scripts take more tokens; a long lesson there may be cut short.

### ISS-109 — General Knowledge removed; the new math curriculum (with tests: tests/test_settings.py, tests/test_math_curriculum.py, tests/e2e/test_screens.py)
- **(Product) General Knowledge is no longer a subject.** The owner's choice: it isn't offered, and a learner who had chosen it no longer has it in her days (her lessons in it stay in her record). The original weekly setup (the owner's personal app) keeps it on Sundays, by the owner's choice (`settings.LEGACY_SUBJECTS`). A learner whose only subject it was is asked to choose again at her next visit.
- **(Content) The math curriculum is the owner's new version**: 9 phases (L0–L8), 160 units, 536 lessons (one per learning outcome, its English text from the file), 811 sources with their licence and use. `tools/math_syllabus.py` writes the syllabus from the file. A learner already in Mathematics keeps her lessons, but the numbering is the new syllabus's: her next lesson is the next number in it. The longest lesson prompt went 6 tokens past its margin (outcomes are whole sentences): the previous and next lessons' titles are shortened in it.


### ISS-110 — The learning system, rebuilt on learning science (with tests: tests/test_learner.py, tests/test_session_loop.py, tests/test_progression_pages.py, tests/test_learnmetrics.py, tests/e2e/test_learning_loop.py)
- **(Design)** `docs/LEARNING_DESIGN.md`, approved by the owner (all seven decisions as recommended).
- **(Learner model)** Knowledge tracing (BKT) for "learned", FSRS for "remembered" and for scheduling review cards; confidence ratings set the review rating; sure-but-wrong comes back first. Existing learners: no level drops because of the change (the floor in `mastery.state`), box-only cards keep their place until answered.
- **(Daily session)** Warm-up → the lesson with two quick checks (hint, second try) → guided practice fading from a worked problem → the six-question check (all marked locally: no marking call) → mixed practice, explaining it back with a rubric, reflection with a judgment of learning. A five-minute day counts. The lesson is written in the background during the warm-up; a rerun of her page no longer stops a background lesson or quiz (it used to: `quizprep.background_ctx`).
- **(Progression)** Unit gates with test-out by taking the check, corrective practice on missed ideas; where-to-start diagnostic (math and goals) with spot checks a week later; capstone at a goal's (or math phase's) end.
- **(Measurement)** `learning_attempts` rows, A/B arms (interleave, fading, retention), the learning dashboard and report.
- **(Pages)** Practice replaces Review in the bar (three tabs); the Knowledge Map is part of the learning map; streak lines left Home (they are in the Learning Record).
- **(Schema, test database only)** `supabase/learning_v2.sql` adds `learning_attempts`, `shared_items`, `shared_item_reports` and their functions; nothing existing is changed. To run once in the test project's SQL Editor.
- **(Found by the journey tests, fixed)** The Practice page stopped on the new kinds of exercise (spot the mistake, worked steps, a problem of her own had no place in a set's order); "Read the lesson again" after a failed check was undone at once (merging the saved copy kept the stage further on: each stage move is now counted, the latest wins); a placement that found every unit known skipped the whole goal (the last unit is now always done); the kinds of exercise ("Multiple choice"…) were shown in English in every language; the day's close said "1 ideas" and "All 1 lessons"; the "Short on time?" menu had no keyboard focus ring; Practice wasn't marked in the bar on Review cards; at tablet width beside the open sidebar the bar ran under the app's ⋮ menu (it now closes up and keeps clear of both). The visual baselines were rewritten (they were already out of date before this work: the old code fails them by the same amount). `test_api_mode` needs a PostgreSQL server and can't run in this container.
- **(Known limits)** BKT and FSRS use published default parameters until there are answers to fit them (`tools/fit_models.py`); lesson length with two quick checks can't be measured without a key (the prompt fits the budget with 150 tokens to spare); the shared bank trusts that the inserting session ran the checker (test site only); translations are machine-quality, not reviewed by native speakers.
