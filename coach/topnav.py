"""The top of every page: Today, then GNOSIS's three areas (Discover, My
Learning, Research), each a short panel of its pages with one line of
metadata, then Search and her account.

Which page is on comes from one place: Streamlit's own navigation (the
page's address). The links are st.page_link, so moving between pages is
Streamlit's routing, unchanged. The area the page belongs to is marked
(#nav-area, style.py), so she always sees where she is."""
import html
import os
from datetime import date

import streamlit as st

from coach import auth, search, settings, ui
from coach import i18n
from coach.i18n import N_, tr, trn


# The site's areas, in order: (key, name, [(label, page title, or None: not built yet)]).
# Pages are found by their title among the ones gnosis.py registered; a part
# GNOSIS doesn't have is listed as such only with SHOW_COMING, never as a link
# to an empty page. Each thing is in one place; a page may be reached from two
# areas only where it serves both (Courses: every subject, and hers).
SECTIONS = (
    ("discover", N_("Discover"), ((N_("Subjects"), "Courses"), (N_("Topics"), "Topics"),
                                  (N_("Math Curriculum"), "Math Curriculum"))),
    ("learning", N_("My Learning"), ((N_("Today"), "Home"), (N_("Learning plan"), "Goals & Settings"),
                                     (N_("Learning map"), "Course"), (N_("Practice"), "Practice"),
                                     (N_("Review cards"), "Review"), (N_("Reading Plan"), "Reading Plan"),
                                     (N_("Learning Record"), "Learning Record"))),
    ("research", N_("Research"), ((N_("Projects"), "Research"), (N_("Assessments"), "Assessments"),
                                  (N_("Certificates"), "Certificates"), (N_("Portfolio"), "Portfolio"))),
)
# which area each page belongs to (the page she is on marks its area in the bar)
AREA_OF = {t: key for key, _, items in SECTIONS for _, t in items if t}
AREA_OF.update({"Home": "", "Subject": "discover", "Unit check": "learning", "Where to start": "learning",
                "Capstone": "research", "Account": "", "New goal": "learning", "Your week": "learning",
                "Schedule": "learning", "Knowledge Map": "learning", "Learning dashboard": ""})
NOT_YET = N_("not available yet")
# The parts not built yet are named only with GNOSIS_SHOW_COMING=1 (a preview
# of the structure); for everyone else the panels hold only what works.
SHOW_COMING = os.environ.get("GNOSIS_SHOW_COMING") == "1"


def _meta(title: str, log: dict) -> str:
    """The one line under a page's name: what is waiting there now."""
    try:
        if title == "Home":
            from coach import catalog, core, curriculum
            today = ui.today()
            topic = ui.topic_for(today)
            plan = curriculum.day_plan(log, topic, core.find_entry(log, today, topic), ui.units_today())
            done = sum(1 for s in plan if s.get("completed"))
            return f"{catalog.name(topic)} · {done}/{len(plan)}" if plan else catalog.name(topic)
        if title == "Review":
            n = len(ui.review_due(log))
            return trn("{n} card due", "{n} cards due", n) if n else tr("Nothing due")
        if title == "Learning Record":
            from coach import core
            return trn("{n} lesson passed", "{n} lessons passed", core.lessons_passed(log))
        if title == "Courses":
            return trn("{n} subject", "{n} subjects", len(settings.SUBJECTS))
    except Exception:          # (a line of metadata never stops the bar)
        return ""
    return ""


def render(pages: list, log: dict, everything: list = (), here: str = None) -> None:
    every = list(pages) + list(everything)
    by_path = {p.url_path: p for p in every}
    home = next((p for p in every if p.title == "Home"), None)
    area = AREA_OF.get(by_path[here].title, "") if here in by_path else ""
    st.html(f'<div id="nav-area" hidden data-area="{area}"></div>')
    with st.container(key="topnav", horizontal=True, vertical_alignment="center", gap=None):
        with st.container(key="topnav_items", horizontal=True, vertical_alignment="center", gap=None):
            if home is not None:
                st.page_link(home, label=tr("Today"))
        menu(every, here, log)
        # cards waiting: a quiet dot on My Learning (place.py puts it there)
        waiting = len(ui.review_due(log))
        st.html(f'<div id="review-due" hidden data-n="{waiting}"></div>')
        if st.button(tr("Search"), icon=":material/search:", key="nav_search"):
            _search(log)
        if auth.is_public():
            auth.account_menu()          # at the right end: who is signed in, Account, Sign out


def _sections():
    """SECTIONS as shown: the parts not built yet only with SHOW_COMING (an
    area left empty goes)."""
    if SHOW_COMING:
        return SECTIONS
    kept = tuple((k, g, tuple((label, t) for label, t in items if t)) for k, g, items in SECTIONS)
    return tuple((k, g, items) for k, g, items in kept if items)


def menu(pages: list, here: str = None, log: dict = None) -> None:
    """The three areas, each a panel: a link to each of its pages (the page
    she is on marked, not linked) with one line of metadata, and the parts
    not built yet named as such. Reading Plan, while she has none, points to
    where it is turned on."""
    by_title = {p.title: p for p in pages}
    log = log if log is not None else {}
    for key, group, items in _sections():
        with st.popover(tr(group), key=f"nav_{key}", on_change="rerun"):
            with st.container(key=f"nav_{key}_list", gap=None):
                st.html(f'<p class="mn-group">{_e(tr(group))}</p>')
                if key == "discover" and st.button(tr("Search"), icon=":material/search:", key="nav_search_panel",
                                                   type="tertiary"):
                    _search(log)          # (on a narrow phone the bar's own Search gives way to this one)
                for label, title in items:
                    page = by_title.get(title) if title else None
                    meta = _meta(title, log) if page is not None else ""
                    if page is not None and page.url_path == here:
                        st.html(tr('<p class="mn-here" aria-current="page">{p0}<small>you are here</small></p>',
                                   p0=_e(tr(label))))
                    elif page is not None:
                        with st.container(key=f"mn_{key}_{title.replace(' ', '_').replace('&', 'and').lower()}", gap=None):
                            st.page_link(page, label=tr(label))
                            if meta:
                                st.html(f'<p class="mn-meta">{_e(meta)}</p>')
                    elif title == "Reading Plan" and "Goals & Settings" in by_title:
                        # straight to its switch (Learning plan → Reading), not the top of that page
                        st.page_link(by_title["Goals & Settings"], label=tr("Reading Plan · off, set it up"),
                                     query_params={"open": "reading"})
                    elif title is None or SHOW_COMING:
                        st.html(f'<p class="mn-soon">{_e(tr(label))}<small>{tr(NOT_YET)}</small></p>')


def _e(text) -> str:
    return html.escape(str(text or ""), quote=True)


SEARCH_PLACEHOLDER = N_("Lessons, goals, review cards, books, your notes…")


def _enter_after_composition() -> None:
    """An Enter pressed while the keyboard still holds the word as a
    suggestion (autocorrect, predictive text, an input method) is ignored by
    the text box, so the first search did nothing (on an iPad the box could
    even end up empty). Such an Enter is remembered and sent again as soon
    as the keyboard settles the word, so the search runs on the first Enter."""
    st.html('<div id="search-enter-hook" hidden></div>'
            "<script>(function(){"
            "const docs=[document];try{if(window.parent&&window.parent.document!==document)docs.push(window.parent.document)}catch(e){}"
            f"const SEL='input[placeholder=\"{_e(tr(SEARCH_PLACEHOLDER))}\"]';"
            "for(const d of docs){if(d.__gnSearchEnter)continue;d.__gnSearchEnter=true;"
            "d.addEventListener('keydown',function(e){const t=e.target;"
            "if(e.key==='Enter'&&(e.isComposing||e.keyCode===229)&&t.matches&&t.matches(SEL))t.__gnEnterLater=true;},true);"
            "d.addEventListener('compositionend',function(e){const t=e.target;"
            "if(!(t.matches&&t.matches(SEL)&&t.__gnEnterLater))return;t.__gnEnterLater=false;"
            "setTimeout(function(){t.dispatchEvent(new KeyboardEvent('keydown',"
            "{key:'Enter',code:'Enter',keyCode:13,which:13,bubbles:true,cancelable:true}));},0);},true);}"
            # opened again: the last query is selected, so what she types replaces it (not glued to it)
            "(function pick(n){let found=false;for(const d of docs){const i=d.querySelector(SEL);if(!i)continue;found=true;"
            "if(!i.__gnOpened){i.__gnOpened=true;i.focus();i.select();}}"
            "if(!found&&n>0)setTimeout(function(){pick(n-1);},50);})(30);"
            "})();</script>", unsafe_allow_javascript=True)


@st.dialog(tr("Search"), width="medium")
def _search(log: dict) -> None:
    query = st.text_input(tr("Search"), key="search_q", label_visibility="collapsed",
                          placeholder=tr(SEARCH_PLACEHOLDER))
    _enter_after_composition()
    from coach import review
    found = search.find(log, query, topics=settings.chosen_subjects(ui.config()), cards=review.cards(log))
    if not settings.reading_on(ui.config()):      # no Reading page to open a book on
        found = [r for r in found if r["open"][0] != "book"]
    if not query.strip():
        st.caption(tr("Type a word or two and press Enter. Every word has to appear; the best matches come first."))
        return
    if not found:
        st.caption(tr('No results for ‘{p0}’.', p0=query.strip()))
        return
    st.caption(trn("{n} result", "{n} results", len(found)))
    with st.container(key="search_results", gap=None):
        for i, r in enumerate(found):
            d = date.fromisoformat(r["date"]) if r["date"] else None
            when = i18n.day_short(d, year=True) if d else ""
            with st.container(key=f"sres_{i}", gap=None):
                st.html(f'<div class="sr"><span class="sr-t">{_e(r["title"])}</span>'
                        f'<span class="sr-m">{_e(when)} · {_e(r["meta"])}</span>'
                        + (f'<span class="sr-s">{_e(r["snippet"])}</span>' if r["snippet"] else "") + "</div>")
                # the whole row is the button (style.py stretches it over the row)
                if st.button(tr('Open {p0}', p0=r['title']), key=f"sopen_{i}"):
                    _open(r)


def _open(result: dict) -> None:
    """Take her to what she found: the day on Progress, the book on Reading,
    a course map (a goal, a lesson still to come), or her review cards."""
    kind, target = result["open"]
    if kind == "course":
        ui.open_course(target)
    if kind == "review":
        st.session_state.rv_query = target           # (Review's own search, already filled in)
        st.switch_page("views/review.py")
    if kind == "day":
        day = date.fromisoformat(target)
        st.session_state.prog_day = target
        st.session_state.prog_month = (day.year, day.month)
        st.session_state.prog_way = "none"
        st.session_state.prog_view_next = "Day"
        st.switch_page("views/records.py")
    else:
        st.session_state.shelf_open = target
        st.switch_page("views/reading.py")
