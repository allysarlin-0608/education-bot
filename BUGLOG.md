# Bug log

Every issue found in the quality audit, logged when found. Severity: P0 data loss / wrong data / security /
crash / blocked · P1 broken feature, wrong numbers, lost input, pass criterion missed · P2 slow, janky,
confusing, layout · P3 cosmetic, copy.

Status: open · fixed (commit) · needs decision.

| ID | Sev | Page / flow | Summary | Status |
|---|---|---|---|---|
| BUG-001 | P1 | Today / quiz (all JSON AI calls) | An unreadable JSON reply showed an error at once, with no automatic retry | fixed (99fe100) |
| BUG-002 | P1 | All AI actions | No overall time limit: a hung or rate-limited request could keep the person waiting minutes | fixed (0e3f046) |
| BUG-003 | P0 | Today / sidebar (API key box) | The Groq key box could put the server's secret key into the page, and appeared in public mode | fixed (add6ad2) |
| BUG-004 | P3 | Reading (books from storage) | normalize_book fills missing dates with the server's date, not the learner's | fixed (cb7ed7d) |
| BUG-005 | P0 | Progress / Backup and restore (import) | A failed import deleted the existing records | fixed (ed7b280) |
| BUG-006 | P0 | Progress / import, and every page reading records | A backup with a field of the wrong type crashed the page | fixed (cb7ed7d) |
| BUG-007 | P2 | Progress / Backup and restore (import) | A file that isn't a backup showed a raw parser error | fixed (7b62327) |
| BUG-008 | P1 | Progress / Backup and restore (import) | Any size of file was read into memory on import | fixed (d58ade9) |
| BUG-009 | P1 | Today / lesson and chat | Leaving while a lesson streamed left a lesson-less day with the quiz offered | fixed (aadd4a9) |
| BUG-010 | P2 | Deploy | Four dependencies were unpinned | fixed (95fc0e4) |
| BUG-011 | P2 | Personal mode / password gate | Unlimited password attempts on the personal app | fixed (b3359f1) |
| BUG-012 | P2 | Account menu (public) | Choosing Settings from the account menu left the menu open over the Settings page | fixed (8316212) |
| BUG-013 | P2 | Settings / browser Back | Back from Settings needed several presses (the page added history entries) | fixed (e17f376) |
| BUG-014 | P3 | Reading / plan preview | 'Adjust a day yourself' closed after every move | fixed (07d6c41) |
| BUG-015 | P2 | Every page (captions) | Caption text fell below 4.5:1 contrast | fixed (171c5a7) |
| BUG-016 | P3 | Today steps / Progress calendar | Locked lesson steps and future or other-month calendar days are 1.7-1.8:1 | fixed (a32027b) |
| BUG-017 | P2 | Top bar (every page) | The account menu and the app menu showed no keyboard focus | fixed (c1d4902) |
| BUG-018 | P2 | Today (and every page) after a save error | After a save error, the next click closed the open panels | fixed (a675a1d) |
| BUG-019 | P2 | Reading / talking with the coach | Leaving while the coach checked a message left it unanswered with no way to resend | fixed (e0078c8) |
| BUG-020 | P3 | Today / quiz | The quiz check's rejection rate wasn't logged | fixed (b1b71cb) |
| BUG-021 | P1 | Today, two tabs or two devices | A tab loaded earlier wrote the lesson a second time and could overwrite the day | fixed (5e01a0e) |
| BUG-022 | P1 | Reading, two tabs or two devices | A tab loaded earlier could erase a reading day checked in another tab | fixed (d2a4a7e) |
| BUG-023 | P2 | Settings, two tabs or two devices | A change in one tab put back settings changed in another | fixed (5c29321) |
| BUG-024 | P0 | Sign-in (Streamlit Cloud, Safari) | Continue with Google stayed on 'Opening Google…' and never opened Google | superseded by BUG-031 (the target="_top" link is refused in every browser now) |
| BUG-025 | P0 | Sign-in (Supabase settings) | Google sign-in ended on Supabase's 500 'unexpected_failure' | fixed (Supabase settings) — Google sign-in confirmed on the test site 2026-12-03 |
| BUG-026 | P2 | Search | Issue E: the first Enter sometimes didn't search (and could leave the box empty) | fixed (0e2e795) |
| BUG-027 | P2 | Today (chat box) | Issue F: the floating chat box covered Retry (and other new controls) | fixed (aa01909) |
| BUG-028 | P1 | Settings (subject showcase) | Issue C: the showcase said 'Not chosen' for a subject Starting level listed as chosen | fixed (18e3af0) |
| BUG-029 | P0 | Today / quiz | Issue A: the first 'Take the quiz' often failed with 'didn't manage' | fixed (5a998f7) — real-model check pending |
| BUG-030 | P0 | Course map (Today, Progress → Subjects) | AttributeError: ui.open_course: new pages ran on an old copy of coach.ui after an update | fixed — see commit |
| BUG-031 | P0 | Sign-in (Streamlit Cloud) | Continue with Google did nothing; the email sign-in's last step and Sign out couldn't leave Cloud's frame either | fixed (6494472) — confirmed on the test site 2026-12-03 (Google sign-in in a new tab) |
| BUG-032 | P2 | Every page (reduced motion) | With "reduce motion" on, two of the new motion rules (marked important) still animated Home and every button | fixed — see commit |
| BUG-033 | P3 | Reading Plan, lessons (reading pages) | The top bar's labels grew with the reading pages' larger text | fixed — see commit |
| BUG-034 | P3 | Learning Record | The smaller figures ("32 days") broke onto two lines beside the large one | fixed — see commit |

## Details

### BUG-001 (P1) — An unreadable JSON reply showed an error at once, with no automatic retry
- **Page / flow:** Today / quiz (all JSON AI calls)
- **Status:** fixed (99fe100)
- **Steps to reproduce:** Take the quiz while the model's first reply isn't JSON (fake: mode=invalid, fail_times=1)
- **Expected:** One automatic retry, then the quiz (criterion 1.5)
- **Actual:** 'The coach didn't manage to reply this time' after one bad reply
- **Root cause:** llm.ask_json returned FAILED on the first parse failure
- **Fix:** ask_json asks once more on an unparseable reply, then the friendly error
- **Files changed:** coach/llm.py, tests/test_llm.py
- **Covered by:** tests/test_llm.py::test_bad_json_once_is_retried_automatically, tests/e2e/test_ai.py::test_an_unreadable_quiz_reply_is_retried_once_automatically

### BUG-002 (P1) — No overall time limit: a hung or rate-limited request could keep the person waiting minutes
- **Page / flow:** All AI actions
- **Status:** fixed (0e3f046)
- **Steps to reproduce:** Groq slow to answer (no timeout set: the client's default is 60 s) or repeated 429s with long retry-after
- **Expected:** A reply, or a clear message with Retry, within 30 s (criterion 1.2)
- **Actual:** Up to 60 s per attempt x 4 attempts plus up to 15 s waits between them
- **Root cause:** groq.Groq created without a timeout; retries counted, not timed
- **Fix:** 20 s timeout per request; retries stop once the next wait would pass ~28 s in all
- **Files changed:** coach/llm.py, tests/test_llm.py
- **Covered by:** tests/test_llm.py::test_retries_stop_within_the_time_budget, ::test_each_request_has_a_timeout, tests/e2e/test_ai.py::test_lesson_errors_show_a_message_and_retry_works


### BUG-004 (P3) — normalize_book fills missing dates with the server's date, not the learner's
- **Page / flow:** Reading (books from storage)
- **Status:** fixed (cb7ed7d)
- **Steps to reproduce:** A stored book without started_on/last_active_on is loaded on Streamlit Cloud (UTC) between 00:00 and 08:00 Taipei
- **Expected:** The learner's local date (ui.today())
- **Actual:** The previous day (server UTC date)
- **Root cause:** books.normalize_book calls new_book(date.today())

### BUG-003 (P0) — The Groq key box could put the server's secret key into the page, and appeared in public mode
- **Page / flow:** Today / sidebar (API key box)
- **Status:** fixed (add6ad2)
- **Steps to reproduce:** Personal app, GROQ_API_KEY set, groq package unavailable: open Today
- **Expected:** No secret ever reaches the page (1.6); a public app never offers a key box
- **Actual:** The password field's value was the server key (sent to the browser)
- **Root cause:** st.text_input(value=st.session_state.api_key), which holds the key from secrets; no mode check
- **Fix:** The box never shows a stored key (value empty); only a personal app shows it; with groq missing it shows only the note
- **Files changed:** views/daily.py, tests/test_app_password.py
- **Covered by:** tests/test_app_password.py::test_the_server_key_never_reaches_the_page

### BUG-005 (P0) — A failed import deleted the existing records
- **Page / flow:** Progress / Backup and restore (import)
- **Status:** fixed (ed7b280)
- **Steps to reproduce:** Progress → Backup and restore → import a backup while the database write fails (fake: /__fail POST learning_entries)
- **Expected:** Existing records kept; the failure reported (criterion 1.4 atomic writes)
- **Actual:** All existing learning_entries rows deleted
- **Root cause:** SupabaseStore.replace: DELETE all, then upsert
- **Fix:** Upsert first, then delete only the rows not in the backup, one by one
- **Files changed:** coach/storage.py, tests/test_storage.py
- **Covered by:** tests/test_storage.py::test_replace_writes_before_it_removes, tests/e2e/test_import.py::test_a_failed_import_keeps_the_records

### BUG-006 (P0) — A backup with a field of the wrong type crashed the page
- **Page / flow:** Progress / import, and every page reading records
- **Status:** fixed (cb7ed7d)
- **Steps to reproduce:** Import {"entries":[{"date":"2026-09-01","topic":"philosophy","session_number":"many"}]}
- **Expected:** Imported with the field ignored, or refused kindly; never a crash (1.6)
- **Actual:** TypeError traceback on Progress (core.level_for_session)
- **Root cause:** parse_log/normalize_book copied values without checking their types
- **Fix:** Type and range checks on every entry, lesson and book field; plan made consistent with chapters
- **Files changed:** coach/core.py, coach/books.py, tests/test_backup_validation.py
- **Covered by:** tests/test_backup_validation.py, tests/e2e/test_import.py::test_wrong_types_never_break_a_page

### BUG-007 (P2) — A file that isn't a backup showed a raw parser error
- **Page / flow:** Progress / Backup and restore (import)
- **Status:** fixed (7b62327)
- **Steps to reproduce:** Progress → Backup and restore → import a .json file that holds plain text, binary, a list or nothing, then Replace
- **Expected:** A plain message that the file isn't a backup and nothing changed (1.9/1.10)
- **Actual:** 'Import failed: Expecting value: line 1 column 1 (char 0)' or a raw validation message; binary files raised UnicodeDecodeError
- **Root cause:** The exception text was shown as-is; UnicodeDecodeError and RecursionError were not caught
- **Fix:** One clear message for any unreadable file; decode errors and deep nesting caught too
- **Files changed:** views/records.py, tests/e2e/test_import.py
- **Covered by:** tests/e2e/test_import.py::test_malformed_files_are_refused_kindly

### BUG-008 (P1) — Any size of file was read into memory on import
- **Page / flow:** Progress / Backup and restore (import)
- **Status:** fixed (d58ade9)
- **Steps to reproduce:** Import a 25 MB JSON file
- **Expected:** Refused with a reason before reading it (1.6 import validation: huge)
- **Actual:** Read and parsed whole; server memory and time grow with the file
- **Root cause:** No size check before json.load
- **Fix:** Files over 20 MB are refused with a message; nothing is changed
- **Files changed:** views/records.py, tests/e2e/test_import.py
- **Covered by:** tests/e2e/test_import.py::test_a_huge_file_is_refused

### BUG-009 (P1) — Leaving while a lesson streamed left a lesson-less day with the quiz offered
- **Page / flow:** Today / lesson and chat
- **Status:** fixed (aadd4a9)
- **Steps to reproduce:** Start this lesson → while the text is still streaming, click Progress → back to Today
- **Expected:** The lesson is either complete or can be started again (1.3 no lost state)
- **Actual:** No lesson text, no Start button; Take the quiz offered on an empty lesson for the rest of the session
- **Root cause:** run_kickoff/run_followup appended the user message to the session chat before streaming; an interrupted run (fast rerun) never reached the pop/append
- **Fix:** The chat is only extended after a complete reply; the request uses a copy
- **Files changed:** views/daily.py, tests/e2e/test_ai.py, tests/e2e/harness/fake_groq.py (chunk_delay)
- **Covered by:** tests/e2e/test_ai.py::test_leaving_while_the_lesson_streams_leaves_no_half_lesson, ::test_clicking_elsewhere_while_a_lesson_is_written_loses_nothing

### BUG-010 (P2) — Four dependencies were unpinned
- **Page / flow:** Deploy
- **Status:** fixed (95fc0e4)
- **Steps to reproduce:** Reboot the app after a new major release of groq/starlette/requests
- **Expected:** The same versions the app was tested with (1.3 stability)
- **Actual:** requirements.txt: groq, requests, tzdata, starlette with no version; any reboot could install an untested release
- **Root cause:** Only streamlit was pinned
- **Fix:** All five pinned to the versions the test suite runs on (resolver dry-run clean)
- **Files changed:** requirements.txt
- **Covered by:** pip install --dry-run -r requirements.txt; full suite

### BUG-011 (P2) — Unlimited password attempts on the personal app
- **Page / flow:** Personal mode / password gate
- **Status:** fixed (b3359f1) — your decision: (b) automatic unlock after a 15-minute cooldown
- **Steps to reproduce:** Personal app: submit wrong passwords in a loop (each new session starts fresh)
- **Expected:** Attempts are limited (1.6 limits not bypassable)
- **Actual:** No limit or delay; only the password's strength protects the data
- **Root cause:** require_password compares and reruns; no attempt counter
- **Fix:** Five wrong tries in a row (counted for the whole server, so a new session doesn't reset it) close the gate for 15 minutes; nothing is checked meanwhile, not even the right password; then it opens by itself. A right password resets the count. A server restart also clears it. Trade-off: someone guessing can keep you out for 15 minutes at a time
- **Files changed:** coach/ui.py
- **Covered by:** tests/test_app_password.py::test_five_wrong_tries_close_the_gate_for_15_minutes_then_it_opens, ::test_a_right_password_resets_the_count

### BUG-012 (P2) — Choosing Settings from the account menu left the menu open over the Settings page
- **Page / flow:** Account menu (public)
- **Status:** fixed (8316212)
- **Steps to reproduce:** Tap the avatar → Settings → the menu is still open on Settings; the next tap on the avatar closes it instead of opening it
- **Expected:** The menu closes when a choice takes you to another page (1.8 floating elements never cover content)
- **Actual:** Popover stayed open across the page change; one extra tap needed
- **Root cause:** st.popover without state tracking keeps its open state in the browser across page changes
- **Fix:** The popover tracks its state (on_change=rerun) and gnosis.py closes it whenever the page changes
- **Files changed:** coach/auth.py, gnosis.py
- **Covered by:** tests/e2e/test_auth.py::test_account_menu_settings_and_sign_out

### BUG-013 (P2) — Back from Settings needed several presses (the page added history entries)
- **Page / flow:** Settings / browser Back
- **Status:** fixed (e17f376)
- **Steps to reproduce:** Today → Progress → Settings → Today, then press the browser's Back repeatedly
- **Expected:** Each Back goes to the previous page once
- **Actual:** Settings → Settings?subject=… → Settings → Progress: 3 Backs to leave Settings; touching a subject added one more each time
- **Root cause:** Settings rewrote ?subject= to follow the focused subject; Streamlit writes query params with history.pushState
- **Fix:** Settings keeps the focused subject in the session and no longer rewrites the address (it still reads ?subject= from links)
- **Files changed:** views/settings.py
- **Covered by:** tests/e2e/test_nav.py::test_top_bar_goes_everywhere_and_back_forward_work

### BUG-014 (P3) — 'Adjust a day yourself' closed after every move
- **Page / flow:** Reading / plan preview
- **Status:** fixed (07d6c41)
- **Steps to reproduce:** Reading → set up a book → open 'Adjust a day yourself' → press Lighter
- **Expected:** The panel stays open for the next move
- **Actual:** It closed each time (and the page jumped), so every further move meant reopening it
- **Root cause:** Each move adds a chat message above the panel; an unkeyed expander at a new position is a new, closed element
- **Fix:** The expander has its own key (and tracks its state), so it stays open
- **Files changed:** coach/reading.py
- **Covered by:** tests/e2e/test_reading.py::test_set_up_adjust_confirm_and_read_day_one

### BUG-015 (P2) — Caption text fell below 4.5:1 contrast
- **Page / flow:** Every page (captions)
- **Status:** fixed (171c5a7)
- **Steps to reproduce:** Progress → a day with nothing recorded; any st.caption, light or dark
- **Expected:** Text contrast at least 4.5:1 (1.7)
- **Actual:** About 2.2:1: #767676 at 60% opacity on white
- **Root cause:** Streamlit fades captions to opacity 0.6; the app's grey (--label-3) was chosen for full opacity. On the off-white cards #767676 was 4.44:1 even without the fade
- **Fix:** Captions at full opacity; --label-3 (light) #767676 → #737373, 4.6:1 on the off-white cards
- **Files changed:** coach/style.py
- **Covered by:** tests/e2e/test_a11y.py::test_names_and_contrast_on_every_page

### BUG-016 (P3) — Locked lesson steps and future or other-month calendar days are 1.7-1.8:1
- **Page / flow:** Today steps / Progress calendar
- **Status:** fixed (a32027b) — your decision: (a) at least 4.5:1
- **Steps to reproduce:** Today: the numbers of locked lessons; Progress: days after today and days of the neighbouring months
- **Expected:** 4.5:1 for text (1.7), unless the control is inactive
- **Actual:** Dimmed by opacity to 1.7:1 (steps) and 1.8:1 (days); both can still be pressed (a message, or the day's card)
- **Root cause:** The dimming was done with opacity, which takes the text below 4.5:1
- **Fix:** The lightest grey that still reads at 4.5:1 (--label-3) instead of opacity; only the activity mark under an outside day still fades
- **Files changed:** coach/style.py
- **Covered by:** tests/e2e/test_a11y.py::test_dimmed_states_contrast (no longer an expected failure), ::test_names_and_contrast_on_every_page (no exemption)

### BUG-017 (P2) — The account menu and the app menu showed no keyboard focus
- **Page / flow:** Top bar (every page)
- **Status:** fixed (c1d4902)
- **Steps to reproduce:** Press Tab through the top bar
- **Expected:** A visible focus ring on every control (1.7)
- **Actual:** The account circle and Streamlit's menu button get focus with nothing drawn
- **Root cause:** Both have box-shadow/outline removed and no :focus-visible style of their own
- **Fix:** The same 1px outline the other controls use
- **Files changed:** coach/style.py
- **Covered by:** tests/e2e/test_a11y.py::test_keyboard_reaches_everything_with_a_visible_focus

### BUG-018 (P2) — After a save error, the next click closed the open panels
- **Page / flow:** Today (and every page) after a save error
- **Status:** fixed (a675a1d)
- **Steps to reproduce:** A save fails (the database refuses a write) → the error shows → open 'My thoughts…' and type
- **Expected:** The panel stays open and what she typed stays in view (1.3 no lost input)
- **Actual:** The first interaction closed the panel (text kept but hidden; Save out of reach)
- **Root cause:** The error was an element on one run and gone on the next, shifting everything under it; Streamlit redraws shifted unkeyed panels as new, closed ones
- **Fix:** show_pending_error always keeps its slot (st.empty), error or not, so nothing below moves
- **Files changed:** coach/ui.py
- **Covered by:** tests/e2e/test_resilience.py::test_a_failed_save_says_so_and_the_next_one_catches_up

### BUG-019 (P2) — Leaving while the coach checked a message left it unanswered with no way to resend
- **Page / flow:** Reading / talking with the coach
- **Status:** fixed (e0078c8)
- **Steps to reproduce:** Reading → I've finished today's reading → write what you read → go to Progress before the coach answers → back to Reading
- **Expected:** Nothing she wrote is lost: either the answer, or her message with Retry (1.3)
- **Actual:** Her message shown without an answer, no Retry; the day not checked
- **Root cause:** _handle_message adds her message before the model call; a cut-off run never reaches the reply or the error path
- **Fix:** The message is marked pending until a reply or an error; a pending one left over is taken back and offered as Retry ('That was interrupted…')
- **Files changed:** coach/reading.py, tests/e2e/test_reading.py
- **Covered by:** tests/e2e/test_reading.py::test_leaving_while_the_coach_reads_loses_nothing

### BUG-020 (P3) — The quiz check's rejection rate wasn't logged
- **Page / flow:** Today / quiz
- **Status:** fixed (b1b71cb)
- **Steps to reproduce:** Take a quiz; read the log
- **Expected:** Every check logs how many questions it rejected (1.5)
- **Actual:** Only a flagged list, and nothing at all when none were flagged
- **Root cause:** One log line inside the flagged branch
- **Fix:** One line per check round: 'quiz check round N: k of n questions rejected'
- **Files changed:** views/daily.py, tests/e2e/test_ai.py
- **Covered by:** tests/e2e/test_ai.py::test_the_answer_check_rewrites_a_flagged_question

### BUG-021 (P1) — A tab loaded earlier wrote the lesson a second time and could overwrite the day
- **Page / flow:** Today, two tabs or two devices
- **Status:** fixed (5e01a0e)
- **Steps to reproduce:** Open Today in tabs A and B → Start this lesson in A → then Start this lesson in B (still showing the button)
- **Expected:** The lesson is written once; B shows it; nothing A did is undone (1.3 no duplicates, 1.4 integrity)
- **Actual:** A second AI call (extra cost) and the stored lesson replaced; any save from B wrote B's old copy of the whole day
- **Root cause:** Each session keeps the day it loaded; the 'already generated' guard only looked at the session's copy
- **Fix:** Every run of Today first re-reads that day's entry (one small read, store.load_entry) and uses it if it's newer; the chats are rebuilt from it
- **Files changed:** coach/storage.py, coach/ui.py, views/daily.py, tests/test_isolation.py (tools/ excluded: not app code)
- **Covered by:** tests/e2e/test_two_tabs.py (both tests)

### BUG-022 (P1) — A tab loaded earlier could erase a reading day checked in another tab
- **Page / flow:** Reading, two tabs or two devices
- **Status:** fixed (d2a4a7e)
- **Steps to reproduce:** Reading open in tabs A and B → in A pass today's check → in B rename a chapter (More options)
- **Expected:** Both changes kept (1.4 integrity)
- **Actual:** B saved its old copy of the book: A's day-1 check was gone
- **Root cause:** save_book writes the whole book from the session's copy, loaded when the page was
- **Fix:** Every run of Reading first re-reads the books (store.load_books) and builds on them
- **Files changed:** coach/storage.py, coach/ui.py, coach/reading.py
- **Covered by:** tests/e2e/test_two_tabs.py::test_reading_in_one_tab_isnt_undone_by_the_other

### BUG-023 (P2) — A change in one tab put back settings changed in another
- **Page / flow:** Settings, two tabs or two devices
- **Status:** fixed (5c29321)
- **Steps to reproduce:** Settings open in tabs A and B → A: pace Focused → B: add a subject
- **Expected:** Both changes kept
- **Actual:** Pace back to Steady: B saved its whole old row with its change
- **Root cause:** Settings are cached for the session and saved as a whole row
- **Fix:** Each change (pace, subjects, reading, level) re-reads the stored settings first and applies itself to them
- **Files changed:** coach/ui.py, views/settings.py
- **Covered by:** tests/e2e/test_two_tabs.py::test_settings_changed_in_one_tab_arent_undone_by_the_other

### BUG-024 (P0) — Continue with Google stayed on 'Opening Google…' and never opened Google
- **Page / flow:** Sign-in (Streamlit Cloud, Safari)
- **Status:** fixed (5d01789) — waiting for your check on the iPad
- **Steps to reproduce:** iPad Safari → the test app on streamlit.app → Continue with Google
- **Expected:** Google's sign-in page opens
- **Actual:** The button turns to 'Opening Google…' and nothing else happens (reported with a screenshot)
- **Root cause:** The link was followed by a script setting window.top.location; on Cloud the app runs in a frame and our scripts run with fewer rights than the page, so Safari refuses. Locally there is no frame, so the tests passed
- **Fix:** The browser follows the link itself (target=_top put back on the sign-in/out links by a small script, no preventDefault); if the window hasn't left after 4 s, a new-tab link is offered
- **Files changed:** coach/auth.py, tests/e2e/test_auth.py
- **Covered by:** tests/e2e/test_auth.py::test_google_invited_and_not_invited (local; the Cloud frame can't be reproduced here)

### BUG-025 (P0) — Google sign-in ended on Supabase's 500 'unexpected_failure'
- **Page / flow:** Sign-in (Supabase settings)
- **Status:** waiting for you: fix the Site URL in Supabase, then sign in
- **Steps to reproduce:** Continue with Google → choose the account
- **Expected:** Back in the app, signed in (or the invite-only note)
- **Actual:** {"code":500,"error_code":"unexpected_failure",...}; Auth log: /callback 'Unhandled server error: parse "http://localhost:3000ht…'
- **Root cause:** Supabase's Site URL (Authentication → URL Configuration) is not a valid URL: the default http://localhost:3000 was left in front of the app's address. Not in the app's code. (First guess, a missing grant for the invite hook, was wrong; that grant is still correct per Supabase's docs and is kept in accounts.sql)
- **Fix:** Set Site URL to exactly https://education-bot-fgcmwuszrzyybm5eduumkb.streamlit.app and check each Redirect URL is one whole URL
- **Files changed:** none (Supabase dashboard); supabase/fix_hook_grant.sql, supabase/accounts.sql (the extra grant)
- **Covered by:** signing in on the test app

### BUG-026 (P2) — Issue E: the first Enter sometimes didn't search (and could leave the box empty)
- **Page / flow:** Search
- **Status:** fixed (0e2e795)
- **Steps to reproduce:** Open search, type a word the keyboard is still suggesting a correction for (e.g. 'fibre' on an iPad), press Enter
- **Expected:** Results (or "No results for '…'") on the first Enter; the query stays in the box
- **Actual:** Nothing searched; the empty-state hint stays (on the iPad the box could end up empty). A second Enter, or a word with no pending suggestion ('fabric'), worked
- **Root cause:** The text box ignores an Enter that arrives while the keyboard is still composing the word (isComposing); search only runs on that Enter. Reproduced with Chrome's input-method events: 3/3 failed before, 3/3 worked after
- **Fix:** A small script in the search dialog remembers such an Enter and sends it again when the keyboard settles the word; the last query is selected on reopening so a new word replaces it instead of being glued to it; empty result now says No results for '…'
- **Files changed:** coach/topnav.py, tests/e2e/test_nav.py
- **Covered by:** tests/e2e/test_nav.py::test_the_first_enter_always_searches (20/20, twice)

### BUG-027 (P2) — Issue F: the floating chat box covered Retry (and other new controls)
- **Page / flow:** Today (chat box)
- **Status:** fixed (aa01909)
- **Steps to reproduce:** Today: tap 'Take the quiz' low on the screen; the quiz fails → Retry appears where the chat box floats
- **Expected:** Every button, field and message she needs is visible above the chat box
- **Actual:** Retry under the box until she scrolled (measured: 1024: Retry 678-722, box from 696; 390: Retry 723-767, box from 715)
- **Root cause:** The box floats over the page (sticky); a redraw that puts a new control in that strip leaves it there, and nothing made focus avoid it. (At the very end of the page the box already takes its own place.)
- **Fix:** A small observer brings a newly drawn control, message or focused field up just above the box (never one in a dropdown, popover or dialog, never her own scrolling). CSS scroll-padding was tried first and removed: it made selectbox option lists jump
- **Files changed:** coach/place.py, gnosis.py, coach/style.py, tests/e2e/test_chat_bar.py
- **Covered by:** tests/e2e/test_chat_bar.py: end of Today in lesson/quiz/result at 390, 768, 1180, 1440 and 1024x420 (keyboard open); Retry brought into view at 390 and 1024; screenshots docs/audit/screens/chat_bar/

### BUG-028 (P1) — Issue C: the showcase said 'Not chosen' for a subject Starting level listed as chosen
- **Page / flow:** Settings (subject showcase)
- **Status:** fixed (18e3af0)
- **Steps to reproduce:** Settings: tap subjects in quick succession (or a tap whose page update isn't seen while it happens); the showcase can keep the tap's state
- **Expected:** The showcase, Starting level, Today and Progress always agree with user_settings.subjects
- **Actual:** Showcase 'Not chosen' for Jewelry & Craft while Starting level listed it (Today and Progress followed the stored row, which was right)
- **Root cause:** A display bug, not a data bug. The server draws the list rows and Starting level from the same row; the showcase's text is set in the browser and believed a tap's optimistic mark (data-on) over the row's server state. That mark was only cleared if a later page change was observed; if not, it stayed indefinitely. (There is no user_subject_levels table: levels are user_settings.subject_levels.)
- **Fix:** A tap's mark counts only while pending (until the row shows the server's answer, at most 2.5 s), and the showcase re-checks after 2.6 s; one helper, settings.chosen_subjects(), reads user_settings.subjects for Settings, Today's schedule (topic_for), Progress and the subject pages
- **Files changed:** coach/motion.py, coach/settings.py, views/settings.py, tests/e2e/test_settings.py
- **Covered by:** tests/e2e/test_settings.py::test_add_remove_readd_every_page_agrees, ::test_the_showcase_never_keeps_a_tap_the_server_didnt_take (fails on the old script with exactly 'Not chosen')

### BUG-029 (P0) — Issue A: the first 'Take the quiz' often failed with 'didn't manage'
- **Page / flow:** Today / quiz
- **Status:** fixed (5a998f7) — the real-model check (30 quizzes, ≥29 on the first click, p95 < 30 s) runs with the test key over two days
- **Steps to reproduce:** Take the quiz while the model writes one question with three options, or its reply is cut off at the reply limit (fake: mode=malformed_quiz / truncated_quiz)
- **Expected:** A quiz on the first click
- **Actual:** 'The coach didn't manage to reply this time' and a Retry
- **Root cause:** quiz.parse needed ten usable questions from one reply: a single slip, or a reply cut off by the reply limit (reasoning tokens count against it), threw the whole quiz away; nothing tried again and nothing was logged. Also the lesson, the quiz and its check together can pass 8000 tokens in a minute (429s)
- **Fix:** Slips repaired where that's safe; complete questions kept from a cut-off reply; only the missing kinds asked for, then the whole quiz again (at most 2 extra calls); requests paced to the minute's allowance; 'Preparing your quiz…' disabled button while it's written (also after Retry). The pipeline is in coach/quizgen.py, measured on the real model by tools/measure_quiz.py
- **Files changed:** coach/quiz.py, coach/quizgen.py, coach/llm.py, coach/tokens.py, views/daily.py
- **Covered by:** tests/test_quiz.py, tests/test_quizgen.py, tests/test_llm.py (pacing, salvage), tests/e2e/test_ai.py::test_an_incomplete_quiz_is_completed_on_the_first_click, ::test_the_quiz_button_says_it_is_preparing_and_cannot_be_pressed_again, ::test_retry_after_a_failed_quiz_also_cannot_be_pressed_twice, ::test_thirty_quizzes_in_a_row_each_on_the_first_click (30/30 on the fake model)

### BUG-030 (P0) — Course map: AttributeError … ui.open_course
- **Page / flow:** Today → Course map, Progress → Subjects → Course map (test site)
- **Steps to reproduce:** An update reaches the running server while nobody is on the site; then open a page that uses the new code
- **Expected:** The new code, whole
- **Actual:** AttributeError: module 'coach.ui' has no attribute 'open_course'
- **Root cause:** Streamlit reads each page file afresh on every run but keeps imported modules (coach.ui, …) in memory; it only reloads them for sessions open at the moment files change. coach.ui is also imported at server start (coach.routes). So an update that landed with no one on the site gave new pages (calling ui.open_course) on the old coach.ui. Reproduced with a minimal Streamlit app; the code in the repository was complete
- **Fix:** coach/__init__.py notes each module's file time when it loads; freshen() at the top of every run drops every coach module (except the server's routes) when any file is newer, so the run loads the new code whole; sessions rebuild their store with it (ui.make_store)
- **Files changed:** coach/__init__.py, gnosis.py, coach/ui.py
- **Covered by:** tests/test_freshen.py; tests/e2e/test_course.py::test_every_way_in_on_every_device (390/820/1180/1440)

### BUG-031 (P0) — Continue with Google did nothing on the test site (Streamlit Cloud's frame)
- **Page / flow:** Sign-in → Continue with Google; the step after an email sign-in; Sign out (test site on streamlit.app)
- **Status:** fixed (6494472); after the test Supabase project was restored, Google sign-in was confirmed on the test site (2026-12-03)
- **Steps to reproduce:** the test site in any browser → Continue with Google
- **Expected:** Google's sign-in page opens
- **Actual:** the button says it is opening Google, then only "If Google didn't open, open it in a new tab" appears. The browser console: "Unsafe attempt to initiate navigation for frame … from frame …/~/+/"
- **Root cause:** Streamlit Cloud shows the app in a frame whose sandbox allows new tabs (allow-popups, allow-popups-to-escape-sandbox) but not navigating the whole window (no allow-top-navigation). BUG-024's fix relied on target="_top" links, which that sandbox now refuses in Chromium as well as Safari. The scripts that sent the window to the email sign-in's last step (`_go`) and that renewed the session (`_reload_for_fresh_session`) were refused the same way. Locally there is no frame, so every test passed.
- **Also found (not in the code):** the test Supabase project's address (mabrvesxnkddehcxbibq.supabase.co) did not resolve at all on 2026-12-03 (Google's public DNS: NXDOMAIN), which is how Supabase shows a paused free project. Until it is restored in the Supabase dashboard, no sign-in or save on the test site can work, so the "new tab" link ended on a browser error page.
- **Fix:** coach/auth.py looks at the frame it is in: where it may not leave, Google opens in a new tab (target=_blank), where sign-in finishes; Sign out and the email sign-in's last step are asked from inside the frame (fetch, which sets or clears the cookie) and the frame is reloaded; session renewal reloads the frame. Where the window may be navigated (no frame, or a frame that allows it), nothing changes.
- **Files changed:** coach/auth.py, tests/e2e/test_auth.py; wording in views/daily.py and coach/locales/*.json (the unit gate's "Missed ideas …", which the no-guilt test caught once its history passed the unit-gate start date)
- **Covered by:** tests/e2e/test_auth.py::test_in_clouds_frame_google_opens_a_new_tab, ::test_in_clouds_frame_email_sign_in_and_sign_out_stay_in_the_frame (the app inside a frame with Cloud's exact sandbox; both fail on the previous code with the live site's error)
