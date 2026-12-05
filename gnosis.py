import streamlit as st

import coach

coach.freshen()     # an update that landed while nobody was here: load the new code whole, not half of it
from coach import auth, i18n, motion, place, settings, style, topnav, ui  # noqa: E402

st.set_page_config(
    page_title="GNOSIS",
    page_icon=":material/school:",
    layout="centered",
    initial_sidebar_state="auto",   # collapsed on phones, so it never covers the page
)
style.inject()
if auth.is_public():
    auth.gate(ui.make_store())    # signed in and invited, before any of their data is loaded
else:
    ui.require_password()      # before any data is loaded
ui.init_state()
ui.apply_language()       # the language she chose, on every device (coach/i18n.py)
st.html(i18n.page_html(), unsafe_allow_javascript=True)      # the page's lang (and right to left where it is)
st.html(motion.words_script(), unsafe_allow_javascript=True)   # what the subject stage says, in it
ui.refresh_settings()     # as stored now: another tab may have changed the pace or the subjects
if st.session_state.get("coach_visit_day") != ui.today():     # one "visit" a day (coach/metrics.py)
    st.session_state.coach_visit_day = ui.today()
    ui.record("visit")
ui.show_pending_error()

ui.sync_goals()           # every goal her settings name is in this session's records
config = ui.config()
if not settings.onboarded(config) or not (settings.is_legacy(config) or settings.chosen_subjects(config)):
    # first time: the setup, on its own, until she presses Start learning. (A set-up
    # account with nothing left to learn, which shouldn't happen, sets up again
    # rather than being shown a subject she never chose.)
    try:
        st.navigation([st.Page("views/setup.py", title="Welcome", default=True)], position="hidden").run()
    except Exception:
        ui.calm_failure("setup")
    st.stop()

# the pages of every day, in the bar (coach/topnav.py)
pages = [st.Page("views/daily.py", title="Home", default=True),
         # practice, review cards and her collection: one page with three tabs (coach/practice_nav.py)
         st.Page("views/practice.py", title="Practice", url_path="practice")]
if settings.reading_on(config):             # no reading plan: no Reading page at all
    pages.append(st.Page("views/reading.py", title="Reading Plan", url_path="reading"))
pages += [
    st.Page("views/records.py", title="Learning Record", url_path="records"),
    st.Page("views/settings.py", title="Goals & Settings", url_path="settings"),
]
# every other part, reached from the Menu (coach/topnav.SECTIONS) and from the pages themselves
# the curriculum: every course, hers first (the Menu)
subjects_page = st.Page("views/subjects.py", title="Courses", url_path="courses")
# (Schedule and Your week were merged into Goals & Settings, Courses and the
# Learning Record: their old addresses still open where they went)
path_page = st.Page("views/path.py", title="Schedule", url_path="path")
# her profile, plan and data (the Menu, and the account menu)
account_page = st.Page("views/account.py", title="Account", url_path="account")
# each subject's world: one page, reached from the subject (not from the bar)
world = st.Page("views/world.py", title="Subject", url_path="subject")
# each subject's course map: reached wherever a subject is named (Today, Record, Goals & Settings, its world)
course_map = st.Page("views/course.py", title="Course", url_path="course")
# a new goal of her own (Goals & Settings → Your goals)
new_goal = st.Page("views/goal.py", title="New goal", url_path="goal")
week_page = st.Page("views/week.py", title="Your week", url_path="week")
# what she knows, idea by idea, and practice on what she knows least (Phase 3)
skills_page = st.Page("views/skills.py", title="Knowledge Map", url_path="skills")
review_page = st.Page("views/review.py", title="Review", url_path="review")    # (Practice's review-cards tab)
# a unit's check, once its lessons are passed (the course map, and Home when a unit is just finished)
unit_page = st.Page("views/unit.py", title="Unit check", url_path="unit")
# the math curriculum, from zero to research, to browse (the Menu, and Courses)
math_page = st.Page("views/math.py", title="Math Curriculum", url_path="math")
# where to start a goal (its diagnostic), and its capstone at the end (docs/LEARNING_DESIGN.md §4)
start_page = st.Page("views/diagnostic.py", title="Where to start", url_path="start")
capstone_page = st.Page("views/capstone.py", title="Capstone", url_path="capstone")
# is it making people learn? (admins: Account → Insights)
learning_page = st.Page("views/learning.py", title="Learning dashboard", url_path="learning")
# Discover → Topics: every subject's topics in one index
topics_page = st.Page("views/topics.py", title="Topics", url_path="topics")
# Research: her own projects, every assessment she has taken, what she has earned, and her work
research_page = st.Page("views/research.py", title="Research", url_path="research")
assessments_page = st.Page("views/assessments.py", title="Assessments", url_path="assessments")
certificates_page = st.Page("views/certificates.py", title="Certificates", url_path="certificates")
portfolio_page = st.Page("views/portfolio.py", title="Portfolio", url_path="portfolio")
others = [subjects_page, path_page, account_page, world, course_map, new_goal, week_page, skills_page, review_page,
          unit_page, math_page, start_page, capstone_page, learning_page, topics_page, research_page,
          assessments_page, certificates_page, portfolio_page]
# Streamlit does the routing; the pages are shown by the connected control
# at the top of every page (coach/topnav.py), not as a list in the sidebar
page = st.navigation(pages + others, position="hidden")
if (entering := st.session_state.pop("enter_world", None)):     # setup just finished: into the first day's subject
    st.switch_page(world, query_params={"subject": entering})
# just signed in after a refresh or a link: back to the page the address named, with its subject
asked = st.session_state.pop("coach_asked_path", None)
target = next((p for p in pages + others if asked and p.url_path == asked), None)
if target is not None and target.url_path != page.url_path:
    st.switch_page(target, query_params=st.query_params.to_dict())
if st.session_state.get("lq_page") != page.url_path:
    st.session_state.account_menu = False      # a menu choice that changed the page closes the menu
    for _area in ("discover", "learning", "research"):
        st.session_state[f"nav_{_area}"] = False
    st.session_state.pop("data_export", None)  # a data download gathered earlier is out of date once she moves on (ISS-026)
# today's day as stored now (another tab or device may have moved on), read
# before the bar and the sidebar so they and the page show the same day
fresh = st.session_state.pop("coach_log_fresh", False)
if page.url_path == "records" and st.session_state.get("lq_page") != page.url_path and not fresh:
    ui.refresh_log(st.session_state.coach_log)   # arriving at Progress: her whole record as stored now (ISS-030)
ui.refresh_entry(st.session_state.coach_log, ui.today(), ui.topic_for(ui.today()))
# how she arrived (coach/design.py MOTION): her first page of the visit, a move
# to another area of GNOSIS (another room), a step within the same area, or
# the same page redrawn; and which way along the bar it went
_titles = {p.url_path: p.title for p in pages + others}
_before = st.session_state.get("lq_page")
_area = lambda path: topnav.AREA_OF.get(_titles.get(path, ""), "")          # noqa: E731
_order = {"": 0, "discover": 1, "learning": 2, "research": 3}
if _before is None:
    _move, _way = "first", "none"
elif _before == page.url_path:
    _move, _way = "stay", "none"
else:
    _move = "room" if _area(_before) != _area(page.url_path) else "step"
    _way = "fwd" if _order.get(_area(page.url_path), 0) >= _order.get(_area(_before), 0) else "back"
st.html(f'<div id="pg-move" hidden data-move="{_move}" data-way="{_way}"></div>')
topnav.render(pages, st.session_state.coach_log, others, page.url_path)
st.html(place.keep_clear(), unsafe_allow_javascript=True)     # new controls never hide under the chat box
# Progress bars flow in on arriving at a page, not on every rerun.
st.session_state.lq_entering = st.session_state.get("lq_page") != page.url_path
st.session_state.lq_page = page.url_path
try:
    page.run()
except Exception:                  # (Streamlit's own stop and rerun aren't Exceptions: they pass)
    ui.calm_failure(page.url_path or "home")
