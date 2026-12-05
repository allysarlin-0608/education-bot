"""Research → Portfolio: the work she shows: the research projects she chose
to show, and every capstone she handed in (coach/research.py). An uneven
grid, the newest first and largest."""
from datetime import date
from html import escape

import streamlit as st

from coach import catalog, i18n, layout, research, ui
from coach.i18n import N_, tr, trn

layout.page("grid")
work = research.portfolio(ui.prefs())
KIND = {"project": N_("Research project"), "capstone": N_("Capstone")}
STAGE = {"idea": N_("Idea"), "active": N_("In progress"), "done": N_("Finished")}

layout.masthead(tr("Portfolio"), kicker=tr("Research & development"),
                meta=trn("{n} piece of work", "{n} pieces of work", len(work)))
if not work:
    st.html('<p class="mh-l">' + tr("Your finished thinking, in one place: research projects you choose to show, "
                                    "and the capstones you hand in.") + "</p>")
    if st.button(tr("Start a research project"), type="primary", key="pf_new"):
        st.session_state.rs_making = True
        st.switch_page("views/research.py")
    st.stop()


def when(iso: str) -> str:
    try:
        return i18n.day_short(date.fromisoformat(iso), year=True)
    except (ValueError, TypeError):
        return ""


tiles = []
for i, w in enumerate(work):
    size = "wide" if i == 0 else ("half" if i in (1, 2) and len(work) > 2 else "")
    tiles.append(f'<article class="tile"{f" data-w={chr(34)}{size}{chr(34)}" if size else ""}>'
                 f'<p class="tile-k">{escape(tr(KIND[w["kind"]]))}</p>'
                 f'<p class="tile-t">{escape(w["title"])}</p>'
                 f'<p class="tile-d">{escape(w["summary"][:280])}</p>'
                 + layout.meta_html(", ".join(catalog.name(t) for t in w["topics"]), tr(STAGE.get(w["status"], "")),
                                    trn("{n} note", "{n} notes", w["notes"]) if w["notes"] else "", when(w["date"]))
                 + "</article>")
st.html('<div class="tiles">' + "".join(tiles) + "</div>")
cols = st.columns([1, 1, 3])
if cols[0].button(tr("Open Research"), key="pf_research"):
    st.switch_page("views/research.py")
