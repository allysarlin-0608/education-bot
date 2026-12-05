"""Research → Certificates: what she has earned. A unit whose check she
passed, a course whose every lesson she passed, a capstone that met its
rubric (coach/research.py derives them from her record each time, so they
always agree with it). Each is a plate in an uneven grid."""
from datetime import date
from html import escape

import streamlit as st

from coach import auth, catalog, i18n, layout, research, settings, ui
from coach.i18n import N_, tr, trn

layout.page("grid")
log = st.session_state.coach_log
topics = list(dict.fromkeys(settings.chosen_subjects(ui.config()) + [e.get("topic") for e in log.get("entries") or []
                                                                         if catalog.known(e.get("topic"))]))
certs = research.certificates(log, ui.prefs(), topics, name=catalog.name)
KIND = {"course": N_("Course completed"), "capstone": N_("Capstone"), "unit": N_("Unit mastered")}
who = (auth.identity() or {}).get("name") if auth.is_public() else ""

layout.masthead(tr("Certificates"), kicker=tr("Research & development"),
                meta=trn("{n} earned", "{n} earned", len(certs)))
if not certs:
    st.html('<p class="mh-l">' + tr("A certificate is earned by passing a unit check, finishing a course, or a "
                                    "capstone that meets its rubric.") + "</p>")
    st.html(layout.flow_html([{"title": tr("Pass a unit's lessons"), "meta": tr("each lesson's check, 80% or more"), "state": "here"},
                              {"title": tr("Take its unit check"), "meta": tr("a mixed set on the whole unit")},
                              {"title": tr("Earn the unit's certificate"), "meta": tr("it appears here at once")}]))
    if st.button(tr("Go to today's lesson"), type="primary", key="ce_today"):
        st.switch_page("views/daily.py")
    st.stop()


def when(iso: str) -> str:
    try:
        return i18n.day_long(date.fromisoformat(iso), year=True)
    except (ValueError, TypeError):
        return ""


order = sorted(certs, key=lambda c: ({"course": 0, "capstone": 1, "unit": 2}[c["kind"]], -int(c["date"].replace("-", "")) if c["date"] else 0))
tiles = []
for i, c in enumerate(order):
    w = "wide" if c["kind"] in ("course", "capstone") and i < 2 else ""
    tiles.append(f'<article class="tile cert" data-kind="{c["kind"]}"{f" data-w={chr(34)}{w}{chr(34)}" if w else ""}>'
                 f'<p class="tile-k">{escape(tr(KIND[c["kind"]]))}</p>'
                 f'<p class="tile-t">{escape(c["title"])}</p>'
                 f'<p class="tile-d">{escape(catalog.name(c["topic"]))}</p>'
                 + layout.meta_html(when(c["date"]), f'{c["score"]}%' if c.get("score") is not None else "",
                                    tr("Awarded to {p0}", p0=who) if who else "")
                 + "</article>")
st.html('<div class="tiles certs">' + "".join(tiles) + "</div>")
