"""Research → Projects: a workspace for her own independent projects. An
index of her projects (by stage) beside the one she is working on: its
question, its stage, a dated research log, its sources, a summary, and
whether it is shown in her portfolio. Kept in her preferences
(coach/research.py); no AI is used here."""
from html import escape

import streamlit as st

from coach import catalog, layout, research, settings, ui
from coach.i18n import N_, tr, trn

layout.page("workspace")
today = ui.today()
projects = research.parse_projects(ui.prefs().get("projects"))
STAGE = {"idea": N_("Idea"), "active": N_("In progress"), "done": N_("Finished")}


def save(new: list) -> bool:
    return ui.update_prefs(projects=new)


def pick(pid: str) -> None:
    st.session_state.rs_open = pid


def create() -> None:
    title = (st.session_state.get("rs_new_title") or "").strip()
    if not title:
        st.session_state.rs_warn = tr("Give it a working title first.")
        return
    p = research.new_project(title, st.session_state.get("rs_new_q") or "", st.session_state.get("rs_new_topics") or [], today)
    if save(projects + [p]):
        st.session_state.rs_open = p["id"]
        for k in ("rs_new_title", "rs_new_q", "rs_new_topics"):
            st.session_state.pop(k, None)
        st.session_state.rs_making = False


layout.masthead(tr("Research"), kicker=tr("Research & development"),
                meta=" · ".join([trn("{n} project", "{n} projects", len(projects)),
                                 trn("{n} in progress", "{n} in progress", sum(p["status"] == "active" for p in projects))]))

index, work = st.columns([1, 2.4], gap="large")
groups = research.by_status(projects)
current = research.find(projects, st.session_state.get("rs_open") or "") or \
    next((p for s in ("active", "idea", "done") for p in groups[s]), None)

with index:
    with st.container(key="rs_index", gap=None):
        if st.button(tr("New project"), icon=":material/add:", key="rs_make", type="primary" if not projects else "secondary",
                     width="stretch"):
            st.session_state.rs_making = True
            st.session_state.rs_open = ""
        for status in ("active", "idea", "done"):
            if not groups[status]:
                continue
            st.html(layout.mark_html(tr(STAGE[status]), aside=str(len(groups[status]))))
            for p in groups[status]:
                on = current is not None and p["id"] == current["id"] and not st.session_state.get("rs_making")
                st.button(p["title"], key=f"rs_pick_{p['id']}", type="tertiary", on_click=pick, args=(p["id"],),
                          icon=":material/arrow_right:" if on else None, width="stretch")

with work:
    if st.session_state.get("rs_making") or not projects:
        st.html(layout.mark_html(tr("Start a project"), 1))
        if not projects:
            st.html('<p class="mh-l">' + tr("A question of your own, followed through: notes as you go, the sources "
                                            "you read, and what you found.") + "</p>")
        st.text_input(tr("Working title"), key="rs_new_title", max_chars=research.TITLE_MAX,
                      placeholder=tr("e.g. Why did Stoicism appeal to Roman emperors?"))
        st.text_area(tr("The question it asks"), key="rs_new_q", max_chars=research.QUESTION_MAX, height=96)
        chosen = settings.chosen_subjects(ui.config())
        st.multiselect(tr("Subjects it draws on"), chosen, key="rs_new_topics", format_func=catalog.name, max_selections=6)
        if (warn := st.session_state.pop("rs_warn", None)):
            st.caption(warn)
        c1, c2 = st.columns([1, 1])
        c1.button(tr("Create project"), type="primary", key="rs_create", on_click=create)
        if projects and c2.button(tr("Cancel"), type="tertiary", key="rs_cancel"):
            st.session_state.rs_making = False
            st.rerun()
    elif current is not None:
        p = current
        st.html(layout.masthead_html(p["title"], kicker=tr(STAGE[p["status"]]), size="m",
                                     lede=p["question"],
                                     meta=" · ".join(x for x in [", ".join(catalog.name(t) for t in p["topics"]),
                                                                 tr("Started {d}", d=p["created"]) if p["created"] else "",
                                                                 tr("Updated {d}", d=p["updated"]) if p["updated"] else ""] if x)))
        stage = st.segmented_control(tr("Stage"), list(STAGE), format_func=lambda s: tr(STAGE[s]),
                                     default=p["status"], key=f"rs_stage_{p['id']}")
        if stage and stage != p["status"]:
            if save(research.changed(projects, p["id"], today, status=stage)):
                st.rerun()

        st.html(layout.mark_html(tr("Research log"), 1, aside=trn("{n} entry", "{n} entries", len(p["notes"]))))
        with st.form(key=f"rs_note_{p['id']}", clear_on_submit=True, border=False):
            note = st.text_area(tr("Today's note"), height=96, max_chars=research.NOTE_MAX,
                                placeholder=tr("What you read, tried or found today…"), label_visibility="collapsed")
            if st.form_submit_button(tr("Add to the log")) and note.strip():
                if save(research.with_note(projects, p["id"], note, today)):
                    st.rerun()
        if p["notes"]:
            st.html('<ol class="rs-log">' + "".join(
                f'<li><span class="rs-d">{escape(n["date"])}</span><p>{escape(n["text"])}</p></li>'
                for n in reversed(p["notes"])) + "</ol>")

        st.html(layout.mark_html(tr("Sources"), 2, aside=str(len(p["sources"]))))
        sources = st.text_area(tr("One per line: a book, an article, a link"), value="\n".join(p["sources"]),
                               key=f"rs_src_{p['id']}", height=110)
        st.html(layout.mark_html(tr("Findings"), 3))
        summary = st.text_area(tr("What you found, in a paragraph"), value=p["summary"], key=f"rs_sum_{p['id']}",
                               height=130, max_chars=research.SUMMARY_MAX)
        shown = st.toggle(tr("Show in my portfolio"), value=p["published"], key=f"rs_pub_{p['id']}")
        new_sources = [s.strip() for s in sources.splitlines() if s.strip()]
        if (new_sources != p["sources"] or summary.strip() != p["summary"] or shown != p["published"]):
            if st.button(tr("Save changes"), type="primary", key=f"rs_save_{p['id']}"):
                if save(research.changed(projects, p["id"], today, sources=new_sources, summary=summary.strip(),
                                         published=shown)):
                    st.toast(tr("Saved."))
                    st.rerun()
        with st.expander(tr("Delete this project")):
            st.caption(tr("Its notes, sources and findings go with it. This can't be undone."))
            if st.button(tr("Delete project"), key=f"rs_del_{p['id']}"):
                if save(research.without(projects, p["id"])):
                    st.session_state.rs_open = ""
                    st.rerun()
