"""Discover → Topics: every topic in GNOSIS, across all its subjects, in one
index. Type to narrow it; a topic opens its subject's learning map. Hers
first, then every other subject."""
from html import escape

import streamlit as st

from coach import catalog, curriculum, layout, settings, ui
from coach.i18n import tr, trn

layout.page("grid")
mine = settings.chosen_subjects(ui.config())
subjects = list(dict.fromkeys(mine + [t for t in settings.SUBJECTS if curriculum.has_syllabus(t)]))


def units_of(t: str) -> list:
    """[(unit name, first lesson, last lesson)] of a subject's syllabus."""
    out = []
    for n, (unit, _title) in enumerate(curriculum._load(t), start=1):
        if not out or out[-1][0] != unit:
            out.append([unit, n, n])
        out[-1][2] = n
    return [tuple(u) for u in out]


index = {t: units_of(t) for t in subjects if curriculum.has_syllabus(t)}
total = sum(len(v) for v in index.values())
layout.masthead(tr("Topics"), kicker=tr("Discover"), size="l",
                meta=" · ".join([trn("{n} topic", "{n} topics", total), trn("{n} subject", "{n} subjects", len(index))]))
query = st.text_input(tr("Find a topic"), key="tp_q", placeholder=tr("e.g. ethics, galaxies, compound interest"),
                      label_visibility="collapsed").strip().lower()

shown = 0
for k, (t, units) in enumerate(index.items(), start=1):
    hits = [u for u in units if not query or query in u[0].lower() or query in catalog.name(t).lower()]
    if not hits:
        continue
    shown += len(hits)
    st.html(layout.mark_html(catalog.name(t), k, aside=(tr("yours") + " · " if t in mine else "")
                             + trn("{n} topic", "{n} topics", len(hits))))
    LIMIT = 24 if not query else 200
    st.html('<ol class="tp-list">' + "".join(
        f'<li><span class="tp-n">{u[1]}–{u[2]}</span><span class="tp-t">{escape(u[0])}</span></li>'
        for u in hits[:LIMIT]) + "</ol>"
        + (f'<p class="meta"><span>{escape(tr("and {n} more", n=len(hits) - LIMIT))}</span></p>' if len(hits) > LIMIT else ""))
    if st.button(tr("Open the learning map"), key=f"tp_open_{t}", type="tertiary", icon=":material/arrow_forward:"):
        ui.open_course(t)
if query and not shown:
    st.caption(tr("No topic matches ‘{p0}’.", p0=query))
