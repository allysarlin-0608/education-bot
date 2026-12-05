"""Research → Assessments: every assessment she has taken, in one place:
lesson checks, unit checks, where-to-start checks and capstones (read from
her record and preferences, coach/research.py). Numbers first, then each
subject's bar, then the list, newest first."""
from collections import defaultdict
from html import escape

import streamlit as st

from coach import catalog, i18n, layout, research, ui
from coach.i18n import N_, tr, trn

layout.page("data")
log = st.session_state.coach_log
rows = research.assessments(log, ui.prefs())
summary = research.assessment_summary(rows)
KIND = {"quiz": N_("Lesson check"), "unit": N_("Unit check"), "placement": N_("Where to start"), "capstone": N_("Capstone")}

layout.masthead(tr("Assessments"), kicker=tr("Research & development"),
                meta=trn("{n} taken", "{n} taken", summary["count"]))
if not rows:
    st.html('<p class="mh-l">' + tr("Each lesson ends with a short check; a unit, with a unit check. "
                                    "Your results will be gathered here.") + "</p>")
    if st.button(tr("Go to today's lesson"), type="primary", key="as_today"):
        st.switch_page("views/daily.py")
    st.stop()

layout.figures([(summary["average"] if summary["average"] is not None else "–", "%", tr("Average score")),
                (summary["passed"], tr("Passed")),
                (summary["kinds"].get("unit", 0), tr("Unit checks")),
                (summary["kinds"].get("capstone", 0), tr("Capstones"))], lead=True)

by_topic = defaultdict(list)
for r in rows:
    if isinstance(r.get("score"), (int, float)):
        by_topic[r["topic"]].append(r["score"])
if by_topic:
    layout.mark(tr("By subject"), 1)
    st.html(layout.bars_html([(catalog.name(t), sum(v) / len(v), tr("{a}% · {n}", a=round(sum(v) / len(v)), n=len(v)))
                              for t, v in sorted(by_topic.items(), key=lambda kv: -len(kv[1]))]))

layout.mark(tr("Every assessment"), 2, aside=tr("newest first"))
kinds = ["all"] + [k for k in KIND if summary["kinds"].get(k)]
show = st.segmented_control(tr("Show"), kinds, default="all", key="as_kind", label_visibility="collapsed",
                            format_func=lambda k: tr("All") if k == "all" else tr(KIND[k])) or "all"
LIMIT = 60
picked = [r for r in rows if show == "all" or r["kind"] == show]


def when(iso: str) -> str:
    try:
        from datetime import date
        return i18n.day_short(date.fromisoformat(iso), year=True)
    except (ValueError, TypeError):
        return ""


st.html('<div class="as-list">' + "".join(
    f'<div class="as-row" data-passed="{str(r["passed"]).lower()}">'
    f'<span class="as-s">{escape(str(r["score"])) + "%" if r["score"] is not None else "–"}</span>'
    f'<span class="as-t">{escape(r["title"])}</span>'
    f'<span class="as-m">{escape(tr(KIND[r["kind"]]))} · {escape(catalog.name(r["topic"]))}'
    + (f' · {escape(trn("{n} try", "{n} tries", r["attempts"]))}' if r["attempts"] and r["attempts"] > 1 else "")
    + f'</span><span class="as-d">{escape(when(r["date"]))}</span></div>'
    for r in picked[:LIMIT]) + "</div>")
if len(picked) > LIMIT:
    st.caption(tr("Showing the latest {n}.", n=LIMIT))
