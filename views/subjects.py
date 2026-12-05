"""Courses: what there is to learn (the curriculum). Her subjects
and goals first, each with how far she is, the lesson that comes next, and
the way to its course map and its world; then the rest of our subjects, each with its course map, and the
way to add it (in Goals & Settings, where what she learns is chosen). Nothing
here changes her settings. No AI call: course maps show titles only. Last, what
there is to browse: the math curriculum (views/math.py)."""
from html import escape

import streamlit as st

from coach import catalog, course, layout, mathcourse, settings, ui, visuals
from coach.i18n import tr, trn

log = st.session_state.coach_log
config = ui.config()
mine = settings.shown_subjects(config)

layout.page("editorial")
c = mathcourse.counts()
layout.masthead(tr("Subjects"), kicker=tr("Discover"), size="xl",
                lede=tr("Each subject is a path of short lessons, from first ideas to real depth."),
                meta=" · ".join([trn("{n} subject", "{n} subjects", len(settings.SUBJECTS)),
                                 trn("{n} of them yours", "{n} of them yours", len(mine))]))


def describe(t: str) -> str:
    if catalog.is_goal(t):
        p = catalog.path(t) or {}
        return p.get("outcome") or tr("Your goal")
    return tr(settings.DESCRIPTIONS.get(t, ""))


def art(t: str, cls: str) -> str:
    if visuals.known(t):
        return visuals.object_html(t, cls)
    initial = escape((catalog.name(t) or "?")[:1].upper())
    return f'<div class="{cls} no-art" aria-hidden="true" data-initial="{initial}"></div>'


def course_row(t: str, k: str, chosen: bool, feature: bool = False) -> None:
    m = course.build(log, t)
    unit = m["units"][m["current"]]["name"] if m["units"] and m["current"] is not None else ""
    nxt = next((x for u in m["units"] for x in u["lessons"] if x["n"] == m["next"]), None) if chosen else None
    meta = ([trn("{n} lesson passed", "{n} lessons passed", m['done']), tr("now in {unit}", unit=unit) if unit else ""]
            if chosen else [tr("{n} parts to start with", n=len(m['units']))])
    kicker = tr(visuals.WORLD[t]["kicker"]) if visuals.known(t) else tr("Your goal")
    with st.container(key=f"sc_{k}_{t}", gap=None):
        st.html(f'<article class="dc{" dc-feature" if feature else ""}">{art(t, "dc-art")}<div class="dc-body">'
                f'<p class="tile-k">{escape(kicker)}</p><p class="dc-t">{escape(catalog.name(t))}</p>'
                f'<p class="tile-d">{escape(describe(t))}</p>'
                + layout.meta_html(*meta)
                + ('<p class="dc-next">' + tr("Next: lesson {n}, {title}", n=nxt["n"], title=escape(nxt["title"]))
                   + "</p>" if nxt else "") + "</div></article>")
        with st.container(key=f"sc_acts_{k}_{t}", horizontal=True):
            if chosen:                     # hers: its map and its world
                if st.button(tr("Learning map"), key=f"sc_map_{k}_{t}", type="tertiary"):
                    ui.open_course(t)
                if visuals.known(t) and st.button(tr('Enter {p0}', p0=catalog.name(t)), key=f"sc_enter_{k}_{t}", type="tertiary"):
                    ui.enter_world(t)
            else:                          # not hers yet: what it covers, and the way to add it
                if st.button(tr("Add to my days"), key=f"sc_add_{k}_{t}", type="tertiary"):
                    st.switch_page("views/settings.py", query_params={"subject": t})
                if st.button(tr("See what it covers"), key=f"sc_map_{k}_{t}", type="tertiary"):
                    ui.open_course(t)


def grid(topics: list, k: str, chosen: bool) -> None:
    """Uneven rows: the first of hers laid wide, the rest in threes."""
    rest = list(topics)
    if chosen and rest:
        course_row(rest.pop(0), k, chosen, feature=True)
    while rest:
        row, rest = rest[:3], rest[3:]
        for col, t in zip(st.columns(3, gap="large"), row):
            with col:
                course_row(t, k, chosen)


with st.container(key="set_sec_mine"):
    layout.mark(tr("Yours"), 1, aside=trn("{n} course", "{n} courses", len(mine)))
    if not mine:
        st.html(tr('<p class="ob-note">No subjects or goals chosen yet. Choose them in Goals & Settings.</p>'))
    grid(mine, "mine", True)

rest = [t for t in settings.SUBJECTS if t not in mine]
if rest and settings.builtin_offered(config, log):         # (new learners: their own goals only)
    with st.container(key="set_sec_more"):
        layout.mark(tr("More subjects"), 2, aside=trn("{n} subject", "{n} subjects", len(rest)))
        grid(rest, "more", False)

with st.container(key="set_sec_reference"):        # a curriculum to browse, not one of her courses
    layout.mark(tr("To browse"), 3)
    with st.container(key="sc_ref_math"):
        st.html(tr('<p class="set-goal"><span>Math, from zero to research</span><b>{p0} phases · {p1} units</b></p><p class="ob-note">The mathematics curriculum in Traditional Chinese: each unit with what it covers, what you\'ll be able to do, what to practise, what to learn first and where the material comes from.</p>', p0=c["phases"], p1=c["units"]))
        if st.button(tr("Open the curriculum"), key="sc_math", type="tertiary"):
            st.switch_page("views/math.py")
    if st.button(tr("Every topic, in one index"), key="sc_topics", type="tertiary", icon=":material/arrow_forward:"):
        st.switch_page("views/topics.py")
