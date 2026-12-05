"""Learning Record: how she's doing overall, her history day by day, and
where she is now in each subject; and, in its second tab, her week in review
(coach/weekview.py).

Two sides: the month on the left, and on the right one view at a time,
switched at its top: the day picked, every session, or the subjects. On a
wide page each side scrolls on its own; on a phone the month comes first
and the view under it. Lessons are read one at a time, a section at a
time, so opening them never makes the page long."""
import calendar
import json
from datetime import date
from html import escape

import streamlit as st

from coach import (catalog, core, curriculum, habit, history, lesson_view, mastery, progress_bar, review, rolling, settings,
                   streaks, ui, visuals, weekview)
from coach import i18n
from coach import layout
from coach.i18n import N_, tr, trn

log = st.session_state.coach_log          # (re-read on arriving here, before the bar: gnosis.py)
today = ui.today()
config = ui.config()
subjects = settings.shown_subjects(config)       # only the subjects she has chosen

st.html('<div id="progress-page" hidden></div>')      # lets the page use the width (style.py)
layout.page("data")
layout.masthead(tr("Learning Record"), kicker=tr("My Learning"),
                meta=trn("{n} lesson passed", "{n} lessons passed", core.lessons_passed(log)))

# two tabs: her whole history, or her week in review (Home's "Last week in
# review" and an old /week link open the second)
st.session_state.rec_tab = st.session_state.pop("rec_tab_next", None) or st.session_state.get("rec_tab", "History")
if log["entries"]:
    tab = st.segmented_control(tr("Record"), [N_("History"), N_("Your week")], key="rec_tab", required=True,
                               label_visibility="collapsed", format_func=tr)
    if tab == "Your week":
        weekview.render(log)
        st.stop()

if not log["entries"]:
    # nothing yet: say what will be here, and the one way to start it
    st.markdown(tr("### Your record starts with your first lesson"))
    st.caption(tr("Each day you learn shows up here: lessons passed, streaks, and what you know."))
    if st.button(tr("Go to today's lesson"), key="prog_start", type="primary"):
        st.switch_page("views/daily.py")


def days(n):
    return trn("{n} day", "{n} days", n)


def go(ym, day=None, way="none"):
    """Show month `ym` (and pick `day`); `way` is the direction the month
    slides in from."""
    st.session_state.prog_month = ym
    st.session_state.prog_way = way
    if day is not None:
        st.session_state.prog_day = day.isoformat()
        st.session_state.prog_view_next = "Day"      # a picked day is shown right away
    st.rerun()


def _day(iso):
    return i18n.day_short(date.fromisoformat(iso))


def lesson_rows(e):
    """The day's lessons, one line each: passed or not, number, title, quiz.
    A lesson carried over from an earlier day shows its quiz from there and
    says so; one passed on a later day says when."""
    rows = []
    for s in e["lessons"]:
        q = curriculum.content(log, e["topic"], s).get("quiz") or {}
        score = f'{q["best"]}%' if q.get("best") is not None else ""
        note = (" · " + tr("from {date}", date=_day(s['from'])) if s.get("from") else
                " · " + tr("passed on {date}", date=_day(s['passed_on'])) if s.get("passed_on") else "")
        rows.append(f'<li class="{"done" if s["completed"] else "open"}"><span class="n">{s["n"]}</span>'
                    f'<span class="t">{escape(s["title"])}{escape(note)}</span><span class="q">{score}</span></li>')
    st.html(f'<ol class="lesson-rows">{"".join(rows)}</ol>')


def show_entry(e, where):
    """One day's session, compact: where it sits in the course, its lessons
    one line each, and a lesson to read on request (one at a time, a section
    at a time). For a session from before the syllabus, her thoughts too.
    `where` keeps widget keys apart when a session shows twice."""
    key = f"{where}_{e['date']}_{e['topic']}"
    if e.get("lessons"):
        curriculum.refresh_titles(e["topic"], e["lessons"])
        ns = [s["n"] for s in e["lessons"]]
        done_count = sum(1 for s in e["lessons"] if s["completed"])
        st.caption(tr('{p0} · Lessons {p1}–{p2} · {p3} · {done_count} of {p4} passed', p0=catalog.name(e['topic']), p1=min(ns), p2=max(ns), p3=tr(e['level']), done_count=done_count, p4=len(ns)))
        lesson_rows(e)
        readable = {s["n"]: curriculum.content(log, e["topic"], s) for s in e["lessons"]}
        readable = {n: s for n, s in readable.items() if s.get("lesson")}
        if readable:
            pick = st.pills(tr("Read a lesson"), list(readable), format_func=lambda n: tr("Lesson {n}", n=n),
                            key=f"read_{key}", label_visibility="collapsed")
            if pick in readable:
                s = readable[pick]
                with st.container(key=f"reader_{key}_{pick}"):
                    st.markdown(tr('**Lesson {p0}: {p1}**', p0=s['n'], p1=s['title']))
                    lesson_view.render_tabs(s["lesson"], e["topic"], key=f"rec_{key}_{s['n']}", title=s.get("title", ""))
        if e.get("followup_question"):
            st.markdown(tr('**Question to explore:** {p0}', p0=e['followup_question']))
        return
    st.caption(f"{catalog.name(e['topic'])} · " + tr("session {n}", n=e['session_number']) + f" · {tr(e['level'])} · "
               + (tr("finished") if e.get("completed") else tr("not finished")))
    if e.get("followup_question"):
        st.markdown(tr('**Question to explore:** {p0}', p0=e['followup_question']))
    reflection = st.text_area(
        tr("My thoughts"),
        value=e.get("reflection", ""),
        key=f"rec_reflection_{key}",
        placeholder=tr("Your thoughts on the question; the coach picks it up next time"),
    )
    if st.button(tr("Save my thoughts"), key=f"rec_save_{key}"):
        e["reflection"] = reflection.strip()
        if ui.save_day(log, e, [], keep=("reflection",)):    # her thoughts, into the day as stored now
            st.toast(tr("Saved."))
        else:
            ui.show_pending_error()
    if e.get("lesson") and st.toggle(tr("Read the lesson"), key=f"rec_lesson_{key}"):
        with st.container(key=f"reader_{key}"):
            lesson_view.render_tabs(e["lesson"], e["topic"], key=f"rec_{key}", title=e.get("title", ""))


# ============================================================
# OVERVIEW: the whole picture in one row
# ============================================================
lessons_passed = core.lessons_passed(log)
streak = streaks.walk(core.streak_dates(log), today)       # (the same walk core.current_streak takes)
figures = {
    N_("Ideas mastered"): f"{mastery.overview(log, today)['total']['mastered']:,}",
    N_("Current streak"): days(core.current_streak(log, today)),
    N_("Longest streak"): days(core.longest_streak(log, today)),
    N_("Days completed"): days(len(core.completed_dates(log))),
    N_("Days studied"): days(len({e['date'] for e in log['entries']})),
    N_("Lessons passed"): f"{lessons_passed:,}",
}
before = progress_bar.seen("progress_figures", **{k.replace(" ", "_"): v for k, v in figures.items()})
# numbers first: lessons passed, the largest; the rest beside it (numbers roll when they change)
order = [N_("Lessons passed"), N_("Current streak"), N_("Longest streak"), N_("Days studied"), N_("Days completed"),
         N_("Ideas mastered")]
st.html('<div class="fgs">' + "".join(
    f'<div class="fg{" fg-lead" if k == 0 else ""}"><span class="fg-v">{rolling.html(figures[label], before.get(label.replace(" ", "_")))}</span>'
    f'<span class="fg-l">{tr(label)}</span></div>'
    for k, label in enumerate(order)) + "</div>")

# the last half year, a day to a square: how much she did each day
from datetime import timedelta as _td
_passed = {}
for _e in log["entries"]:
    _n = sum(1 for _s in _e.get("lessons") or [] if _s.get("completed"))
    _passed[_e["date"]] = _passed.get(_e["date"], 0) + _n + (1 if _e.get("lessons") else 0)
_start = today - _td(days=today.weekday() + 7 * 25)
_cells = [((_start + _td(days=i)).isoformat(), min(3, _passed.get((_start + _td(days=i)).isoformat(), 0)))
          for i in range((today - _start).days + 1)]
st.html(layout.mark_html(tr("The last six months"), aside=trn("{n} day studied", "{n} days studied",
                                                             sum(1 for _, v in _cells if v))))
st.html(layout.heat_html(_cells, tr("Days studied in the last six months")))

# what she knows (coach/mastery.py): ideas mastered and solid, not only lessons finished
known = mastery.overview(log, today)["total"]
if sum(known.values()):
    with st.container(key="prog_skills", horizontal=True, vertical_alignment="center"):
        met = known["learning"] + known["solid"] + known["mastered"]
        st.html(tr('<p class="prog-rest"><b>What you know:</b> {mastered} mastered, {solid} solid, {learning} still being learned, of {met} ideas you\'ve met.</p>', mastered=known["mastered"], solid=known["solid"], learning=known["learning"], met=met))
        if st.button(tr("Learning map"), type="tertiary", key="prog_skills_open"):
            st.switch_page("views/skills.py")

# how her streak is kept: rest days, in one calm line
with st.container(key="prog_habit", horizontal=True, vertical_alignment="center"):
    st.html(f'<p class="prog-rest">{escape(streaks.explain(streak))}</p>')

# the milestones she has reached (coach/habit.py), newest kinds last
reached = habit.milestones(log, today)
if reached:
    with st.expander(tr('Milestones · {p0}', p0=len(reached))):
        st.html('<ul class="ms-list">' + "".join(f"<li>{escape(m['text'])}</li>" for m in reversed(reached)) + "</ul>")

# her review collection (coach/review.py): one quiet way in
if (deck := review.cards(log)):
    waiting = len(ui.review_due(log))
    with st.container(key="prog_review"):
        if st.button(trn("Review collection · {n} card", "Review collection · {n} cards", len(deck))
                     + (" · " + tr("{n} due today", n=waiting) if waiting else ""), type="tertiary", key="prog_review_open"):
            st.session_state.rv_view = "Today" if waiting else "Collection"
            st.switch_page("views/review.py")

# the month and day shown: today if she has studied today, otherwise the last day she did
now = (today.year, today.month)
last = max((e["date"] for e in log["entries"] if e["date"] <= today.isoformat()), default=today.isoformat())
start = today.isoformat() if history.entries_on(log, today) else last
picked = date.fromisoformat(st.session_state.setdefault("prog_day", start))
if "prog_month" not in st.session_state or st.session_state.get("prog_month_for") != start:
    st.session_state.prog_month, st.session_state.prog_month_for = (picked.year, picked.month), start
year, month = st.session_state.prog_month
way = st.session_state.get("prog_way", "none")


def toward(ym):
    """Which way a move to month `ym` slides: from the right going forward."""
    return "none" if ym == (year, month) else "next" if ym > (year, month) else "prev"


def view_day():
    """The day picked: new for each day, so it eases in."""
    with st.container(key=f"prog_day_{picked.isoformat()}"):
        stats = history.day_stats(log, picked, today)
        st.markdown("#### " + i18n.day_long(picked, year=picked.year != today.year))
        on_day = history.entries_on(log, picked)
        if not on_day:
            planned = catalog.name(ui.topic_for(picked))
            if stats["status"] == "future":
                st.caption(tr('Coming up: {planned}.', planned=planned))
            elif settings.is_legacy(config):
                st.caption(tr('Nothing recorded. {weekday} is for {planned}.', weekday=i18n.weekday(picked), planned=planned))
            elif picked >= settings.start_day(config, ui.TIMEZONE):
                st.caption(tr('Nothing recorded. This day was for {planned}.', planned=planned))
            else:
                st.caption(tr("Nothing recorded."))
        else:
            st.markdown('<span class="day-status">' + {"done": tr("Completed"), "partial": tr("Partly done")}.get(
                stats["status"], "") + "</span>", unsafe_allow_html=True)
            for e in on_day:
                show_entry(e, "day")
    if st.session_state.pop("prog_reveal", False):
        # a day just picked: if its card is out of sight (on a phone it sits
        # below the month), bring it up; beside the month it stays put
        st.html('<script>(function go(n) { const w = window.parent; const e = w.document.querySelector(\'[class*="st-key-prog_day_"]\');'
                ' if (!e) { if (n) setTimeout(() => go(n - 1), 80); return; }'
                ' const r = e.getBoundingClientRect();'
                ' if (r.top > w.innerHeight - 140 || r.bottom < 80) e.scrollIntoView({behavior: "smooth", block: "start"});'
                ' })(20);</script>', unsafe_allow_javascript=True)



def view_sessions():
    """Every session, newest first, a page at a time."""
    PAGE = 10
    if log["entries"]:
        with st.container(key="sessions_head", horizontal=True, vertical_alignment="center"):
            count_spot = st.empty()          # (the switch above already names the view)
            if st.session_state.get("sessions_topic") not in ("all", *subjects):
                st.session_state.pop("sessions_topic", None)     # a subject she has since taken out
            topic_filter = st.selectbox(
                tr("Subject"),
                ["all", *subjects],
                format_func=lambda k: tr("All subjects") if k == "all" else catalog.name(k),
                label_visibility="collapsed",
                key="sessions_topic",
            )
        entries = [e for e in reversed(log["entries"])
                   if topic_filter == "all" or e["topic"] == topic_filter]
        count_spot.markdown('<span class="view-count">' + trn("{n} session", "{n} sessions", len(entries)) + "</span>",
                            unsafe_allow_html=True)
        if not entries:
            st.caption(tr("Nothing recorded for this subject yet."))
        shown = st.session_state.setdefault("sessions_shown", PAGE)
        with st.container(key=f"sessions_list_{topic_filter}"):      # a new filter eases in
            for e in entries[:shown]:
                day = date.fromisoformat(e["date"])
                mark = "●" if e.get("completed") else "○"
                title = e.get("title") or catalog.name(e["topic"])
                with st.expander(f"{mark} {i18n.day_short(day, year=True)} · {title}"):
                    if st.button(tr("Show on the calendar"), key=f"oncal_{e['date']}_{e['topic']}", type="tertiary"):
                        st.session_state.prog_reveal = True
                        go((day.year, day.month), day, way=toward((day.year, day.month)))
                    show_entry(e, "list")
        if len(entries) > shown:
            if st.button(tr('Show {p0} more of {p1}', p0=min(PAGE, len(entries) - shown), p1=len(entries) - shown), key="sessions_more"):
                st.session_state.sessions_shown = shown + PAGE
                st.rerun()



def view_subjects():
    """Each subject and the topic (unit) she is in now; Reading links to its page."""
    shown = subjects + (["reading"] if settings.reading_on(config) else [])
    with st.container(key="subj_list"):
        for key in shown:
            label = catalog.name(key)
            if curriculum.has_syllabus(key):
                p = curriculum.progress(log, key)
                unit = curriculum.unit_progress(log, key)
                level = core.lesson_level(min(p["done"] + 1, curriculum.TOTAL), settings.start_level(config, key), key)
                progress_bar.render(
                    f"course_{key}", label, unit["done"], unit["total"],
                    (tr("{done} of {written} lessons", done=f"{p['done']:,}", written=f"{p['written']:,}")
                     if catalog.is_goal(key) else      # her goal's whole path; else as on its world page and course map
                     tr("{done} of {written} written so far", done=f"{p['done']:,}", written=f"{p['written']:,}"))
                    + f" · {tr(level)}",
                    label="", compact=True, topic=unit["unit"],
                )
                with st.container(key=f"prog_links_{key}", horizontal=True):
                    if visuals.known(key):        # into its world (a goal of hers has none)
                        with st.container(key=f"enter_{key}", horizontal=True):
                            if st.button(tr('Enter {label}', label=label), type="tertiary", key=f"prog_world_{key}"):
                                ui.enter_world(key)
                    if st.button(tr("Learning map"), type="tertiary", key=f"prog_course_{key}"):
                        ui.open_course(key)
                continue
            # Reading has no syllabus: one line, the books finished, and the way to the shelf
            finished = sum(1 for b in log["books"] if b["status"] == "finished")
            st.page_link("views/reading.py", label=trn('{label} · {n} book finished', '{label} · {n} books finished', finished, label=label))


# ============================================================
# TWO SIDES: the month | one view at a time (the day, every session, the subjects)
# ============================================================
VIEWS = [N_("Day"), N_("Sessions"), N_("Subjects")]
with st.container(key="prog_main"):
    month_col, panel_col = st.columns([5, 6], gap="large")

with month_col:
    summary = history.month_summary(log, year, month, today)
    with st.container(key="cal_head", horizontal=True, vertical_alignment="center"):
        st.markdown("#### " + i18n.month_year(date(year, month, 1)))
        with st.container(key="cal_nav", horizontal=True, horizontal_alignment="right", gap="small"):
            if st.button("‹", key="cal_prev"):
                go(history.shift(year, month, -1), way="prev")
            if st.button(tr("Today"), key="cal_today", disabled=(year, month) == now and picked == today):
                go(now, today, way=toward(now))
            if st.button("›", key="cal_next"):
                go(history.shift(year, month, 1), way="next")
    st.markdown('<span class="cal-summary">' + progress_bar.rolled(   # the month's numbers roll when it changes
        "cal_summary", tr("{studied} studied · {completed} completed", studied=days(summary['studied']),
                          completed=days(summary['completed'])) + " · "
                       + trn("{n} lesson passed", "{n} lessons passed", summary['lessons']))
                + "</span>", unsafe_allow_html=True)

    # weekday names; on the old weekly schedule, each with the subject that day of the week is for
    weekly = settings.is_legacy(config)
    st.html('<div class="cal-week">' + "".join(
        f'<span><b>{tr(name[:3])}</b>'
        + (f'<i>{history.short_topic(core.WEEKDAY_TOPIC[k])}</i>' if weekly else "") + "</span>"
        for k, name in enumerate(core.WEEKDAYS)) + "</div>")
    # the grid is new for each month (its key names the month), so it slides in
    with st.container(key=f"calgrid_{year}_{month}_{way}"):
        for w, week in enumerate(history.month_grid(log, year, month, today)):
            with st.container(key=f"calw_{w}", horizontal=True):
                for d in week:
                    name = (f"cal_{d['date'].isoformat()}_{d['status']}_a{history.amount(d)}"
                            + ("" if d["in_month"] else "_out") + ("_today" if d["date"] == today else "")
                            + ("_rest" if d["date"] in streak["rest_days"] else "")
                            + ("_sel" if d["date"] == picked else ""))
                    # (no hover tip: Streamlit draws a second button for it; the day
                    # card says it all once the day is picked)
                    if st.button(str(d["date"].day), key=name):
                        st.session_state.prog_reveal = True     # on a phone the day shows below: bring it up
                        ym = (d["date"].year, d["date"].month)
                        go(ym, d["date"], way=toward(ym))
    st.html(f'<div class="cal-key"><span><i class="k-done"></i>{tr("Completed")}</span>'
            f'<span><i class="k-part"></i>{tr("Partly done")}</span>'
            + (f'<span><i class="k-rest"></i>{tr("Rest day")}</span>' if streak["rest_days"] else "") +
            f'<span>{tr("The line under a day grows with the lessons passed")}</span></div>')

with panel_col:
    # one view at a time, so the right side stays calm: the day picked on the
    # calendar, every session, or the subjects. Each eases in when switched to.
    st.session_state.setdefault("prog_view", "Day")
    if (pending := st.session_state.pop("prog_view_next", None)):
        st.session_state.prog_view = pending
    view = st.segmented_control(tr("Show"), VIEWS, key="prog_view", required=True,
                                label_visibility="collapsed", width="stretch", format_func=tr) or "Day"
    with st.container(key=f"view_{view.lower()}"):
        {"Day": view_day, "Sessions": view_sessions, "Subjects": view_subjects}[view]()


# ============================================================
# BACKUP: tucked away, one click to open
# ============================================================
MAX_BACKUP_BYTES = 20_000_000     # a year of daily lessons is a few MB; anything much bigger isn't ours

with st.expander(tr("Backup and restore")):
    if ui.using_cloud():
        st.caption(tr("Your records are in the Supabase database, so they survive app restarts. "
                   "Download a copy if you'd like one of your own."))
    else:
        st.caption(tr("Your records are on the app's server and may be wiped when Streamlit Cloud restarts, "
                   "so download a backup now and then."))
    st.download_button(
        tr("Download a backup"),
        data=json.dumps(log, ensure_ascii=False, indent=2),
        file_name=f"learning_log_{today.isoformat()}.json",
        mime="application/json",
    )
    uploaded = st.file_uploader("Import a backup", type="json")
    if uploaded is not None and st.button(tr("Replace my records with this backup")):
        new_log = None
        if uploaded.size > MAX_BACKUP_BYTES:
            st.error(tr('This file is too large to be a backup from this app (over {p0} MB), so nothing was changed.', p0=MAX_BACKUP_BYTES // 1_000_000))
        else:
            try:
                new_log = core.parse_log(json.loads(uploaded.getvalue().decode("utf-8")))
            except (ValueError, UnicodeDecodeError, RecursionError):   # json errors are ValueErrors
                st.error(tr("This file isn't a backup from this app, so nothing was changed."))
        if new_log is not None:
            if ui.replace_log(new_log):
                st.session_state.coach_log = new_log
                ui.reset_chat()
                st.rerun()
