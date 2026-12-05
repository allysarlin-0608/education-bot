"""Account: who she is (Profile), her plan (Subscription), and her account
settings: a copy of her data or all of it deleted; for admins, who may sign
in and whether GNOSIS works (Insights), and a way to run the setup again
(to test it; nothing is deleted). Her learning settings are Goals & Settings
(views/settings.py).

The plan is shown as it is: everyone is on Free while plans are prepared
(coach/plans.py: nothing enforced, no payment exists); the plan she chose in
the setup is shown as her choice, never as a paid subscription."""
import json
from datetime import timedelta
from html import escape

import streamlit as st

from coach import auth, directions, metrics, plans, reports, settings, storage, ui
from coach import layout
from coach.i18n import N_, tr

st.html('<div id="settings-page" hidden></div>')        # (the same quiet sections as Goals & Settings)
layout.page("data")
_who = auth.identity() if auth.is_public() else None
_log = st.session_state.coach_log
_prefs = ui.prefs()
from coach import catalog as _catalog, core as _core, research as _research
_topics = list(dict.fromkeys(settings.chosen_subjects(ui.config()) + [e.get("topic") for e in _log.get("entries") or []
                                                                          if _catalog.known(e.get("topic"))]))
layout.masthead((_who or {}).get("name") or tr("Your profile"), kicker=tr("Profile"),
                meta=" · ".join(x for x in [(_who or {}).get("email", ""),
                                            ", ".join(_catalog.name(t) for t in settings.chosen_subjects(ui.config()))] if x))
layout.figures([(_core.lessons_passed(_log), tr("Lessons passed")),
                (_core.current_streak(_log, ui.today()), tr("days"), tr("Current streak")),
                (len(_research.certificates(_log, _prefs, _topics, name=_catalog.name)), tr("Certificates")),
                (len(_research.parse_projects(_prefs.get("projects"))), tr("Research projects")),
                (len(_research.portfolio(_prefs)), tr("In portfolio"))], lead=True)
with st.container(key="pf_links", horizontal=True):
    for _label, _page, _k in ((N_("Learning Record"), "views/records.py", "rec"), (N_("Certificates"), "views/certificates.py", "cert"),
                              (N_("Portfolio"), "views/portfolio.py", "port"), (N_("Research"), "views/research.py", "res")):
        if st.button(tr(_label), key=f"pf_go_{_k}", type="tertiary", icon=":material/arrow_forward:"):
            st.switch_page(_page)
layout.mark(tr("Account"), aside=tr("profile, plan and data"))

# ---------- Profile ----------
with st.container(key="set_sec_profile"):
    st.markdown(tr("#### Profile"))
    who = auth.identity() if auth.is_public() else None
    if who:
        st.html('<dl class="ob-summary acct-profile">'
                + (f'<div><dt>{tr("Name")}</dt><dd>{escape(who["name"])}</dd></div>' if who["name"] else "")
                + f'<div><dt>{tr("Email")}</dt><dd>{escape(who["email"])}<small>{tr("You sign in with it")}</small></dd></div></dl>'
                + '<p class="ob-note">' + tr("Your name and picture come from the way you signed in.") + "</p>")
    else:
        st.html(tr('<p class="ob-note">This is your personal GNOSIS: there is no account to sign in to, '
                "and your learning is kept with this app.</p>"))

# ---------- About you: who she said she is in the setup (fewer questions later) ----------
OTHER = N_("Something else")
IDENTITY_OPTIONS = [N_("Not set"), *directions.IDENTITIES, OTHER]


def _chosen() -> str:
    # The options are shown already translated (a translating format_func
    # trips Streamlit's test harness), so map the label back to its value.
    labels = [tr(o) for o in IDENTITY_OPTIONS]
    shown = st.session_state.get("acct_identity")
    return IDENTITY_OPTIONS[labels.index(shown)] if shown in labels else "Not set"


def set_identity() -> None:
    pick = _chosen()
    own = str(st.session_state.get("acct_identity_own") or "").strip()[:60]
    ui.update_prefs(identity=own if pick == OTHER else ("" if pick == "Not set" else pick))


with st.container(key="set_sec_about"):
    st.markdown(tr("#### About you"))
    now = ui.prefs().get("identity", "")
    start = now if now in directions.IDENTITIES else (OTHER if now else "Not set")
    st.selectbox(tr("Who you are"), [tr(o) for o in IDENTITY_OPTIONS], key="acct_identity",
                 index=IDENTITY_OPTIONS.index(start), on_change=set_identity)
    if _chosen() == OTHER:
        st.session_state.setdefault("acct_identity_own", "" if now in directions.IDENTITIES else now)
        st.text_input(tr("In a few words"), key="acct_identity_own", max_chars=60, on_change=set_identity)
    st.html(tr('<p class="ob-note">It shapes the ideas and goals suggested when you add something to learn.</p>'))

# ---------- Subscription (only once plans are shown: coach/plans.SHOWN) ----------
if plans.SHOWN:
    with st.container(key="set_sec_plan"):
        st.markdown(tr("#### Subscription"))
        current = plans.plan_of(ui.config())
        chosen = ui.prefs().get("plan_choice")
        rows = [(tr("Your plan"), tr(plans.NAMES[current]), tr(plans.price_line(current)))]
        if plans.known(chosen) and chosen != current:
            rows.append((tr("You chose"), tr(plans.NAMES[chosen]), tr(plans.price_line(chosen))))
        rows.append((tr("Payments"), tr("None"), tr("Nothing has been charged")))
        st.html('<dl class="ins-list">' + "".join(
            f'<div><dt>{escape(a)}</dt><dd>{escape(b)}<small>{escape(c)}</small></dd></div>' for a, b, c in rows) + "</dl>"
            + '<p class="ob-note">' + tr("Paid plans aren't open yet. While they are being prepared, everyone can use every "
                                         "feature that exists, at no cost. Upgrading, changing and cancelling a plan will "
                                         "be here once payments open.") + "</p>")


# ---------- Invites (public, admins only): who may sign in while in beta ----------
def _email_ok(e: str) -> bool:
    return "@" in e and "." in e.split("@")[-1] and " " not in e


def add_invite() -> None:
    email = st.session_state.inv_email.strip().lower()
    if not _email_ok(email):
        st.session_state.inv_problem = tr("That doesn't look like an email address.")
        return
    try:
        st.session_state.coach_store.add_invite(email, st.session_state.inv_note.strip())
    except storage.StorageError as e:
        st.session_state.inv_problem = tr("Couldn't add it ({e}).", e=e)
        return
    st.session_state.inv_email = st.session_state.inv_note = ""


def remove_invite(email: str) -> None:
    try:
        st.session_state.coach_store.remove_invite(email)
    except storage.StorageError as e:
        st.session_state.inv_problem = tr("Couldn't remove it ({e}).", e=e)


if auth.is_admin():
    with st.container(key="set_sec_invites"):
        st.markdown(tr("#### Invites"))
        st.html(tr('<p class="ob-note">Only these emails can sign in. A change takes effect at once.</p>'))
        with st.container(key="inv_add", horizontal=True, vertical_alignment="bottom"):
            st.text_input(tr("Email"), key="inv_email", placeholder=tr("name@example.com"))
            st.text_input(tr("Note"), key="inv_note", placeholder=tr("Optional"))
            st.button(tr("Invite"), key="inv_add_btn", on_click=add_invite)
        problem_i = st.session_state.pop("inv_problem", "")
        if problem_i:
            st.html(f'<p class="ob-note">{escape(problem_i)}</p>')
        try:
            invites = st.session_state.coach_store.list_invites()
        except storage.StorageError as e:
            invites = []
            st.html(tr('<p class="ob-note">Couldn\'t load the list ({p0}).</p>', p0=escape(str(e))))
        for inv in invites:
            slug = "".join(c if c.isalnum() else "_" for c in inv["email"])
            with st.container(key=f"inv_row_{slug}", horizontal=True, vertical_alignment="center"):
                st.html(f'<p class="set-level"><span>{escape(inv["email"])}</span>'
                        f'<b>{escape(inv.get("note") or "")}</b></p>')
                st.button(tr("Remove"), key=f"inv_rm_{slug}", type="tertiary",
                          on_click=remove_invite, args=(inv["email"],))


# ---------- Insights (public, admins only): whether GNOSIS works (coach/metrics.py) ----------
if auth.is_admin():
    with st.container(key="set_sec_insights"):
        st.markdown(tr("#### Insights"))
        if st.button(tr("Open the learning dashboard"), type="tertiary", key="ins_learning"):
            st.switch_page("views/learning.py")
        since = st.date_input(tr("People who signed up since"), value=ui.today() - timedelta(days=30),
                              max_value=ui.today(), key="ins_since")
        try:
            m = st.session_state.coach_store.metrics(since, ui.today())
        except storage.StorageError as e:
            st.html(tr('<p class="ob-note">Couldn\'t load the numbers ({p0}). If the goals tables aren\'t set up yet, run supabase/goals.sql first.</p>', p0=escape(str(e))))
        else:
            rows = [("Signed up", str(m["signed_up"]), ""),
                    ("Set a goal or subjects", str(m["set_up"]), metrics.share(m["set_up"], m["signed_up"])),
                    ("Passed a first lesson", str(m["first_lesson"]), metrics.share(m["first_lesson"], m["signed_up"])),
                    ("Came back the next day", str(m["came_back_next_day"]),
                     metrics.share(m["came_back_next_day"], m["eligible_next_day"])),
                    ("Still active after a week", str(m["active_after_a_week"]),
                     metrics.share(m["active_after_a_week"], m["eligible_week"])),
                    ("Lessons per learner per week", str(m["lessons_per_learner_week"]), ""),
                    ("Reminders shown", str(m.get("reminders_shown", 0)), ""),
                    ("…followed by a lesson that day", str(m.get("reminded_sessions", 0)),
                     metrics.share(m.get("reminded_sessions", 0), m.get("reminders_shown", 0)))]
            st.html('<dl class="ins-list">' + "".join(
                f'<div><dt>{escape(a)}</dt><dd>{escape(b)}<small>{escape(c)}</small></dd></div>' for a, b, c in rows)
                + "</dl>")
            st.html(tr('<p class="ob-note">Counts only: no lesson, answer or goal text is kept for these. '
                    "Next day and a week are out of the people who signed up at least that long ago.</p>"))
            # Phase 3: is learning happening? (learning_signals, supabase/mastery.sql; all learners, since the date)
            g = lambda k: int(m.get(k) or 0)          # noqa: E731
            learning = [
                ("Ideas got wrong, then right later", f"{g('recovered')} of {g('missed')}",
                 metrics.share(g("recovered"), g("missed")),
                 "After a mistake, how often the idea is answered right on a later day."),
                ("Still known after two weeks", f"{g('held')} of {g('held') + g('slipped')}",
                 metrics.share(g("held"), g("held") + g("slipped")),
                 "Solid or mastered ideas asked again 14+ days after their last practice."),
                ("Ideas mastered", str(g("mastered")), "", "Ideas that reached mastered (known again and again over time)."),
                ("Practice sets finished", str(g("practice_done")), "", ""),
                ("Ideas explained back", str(g("explained")), "", ""),
                ("Questions to the coach", str(g("tutor_question")), "", ""),
                ("…that showed a misunderstanding", str(g("tutor_confused")),
                 metrics.share(g("tutor_confused"), g("tutor_question")), "These ideas come back in Review the next day."),
            ]
            st.markdown(tr("##### Learning"))
            st.html('<dl class="ins-list">' + "".join(
                f'<div><dt>{escape(a)}{f"<small>{escape(d)}</small>" if d else ""}</dt>'
                f'<dd>{escape(b)}<small>{escape(c)}</small></dd></div>' for a, b, c, d in learning) + "</dl>")
            if "missed" not in m:
                st.html(tr('<p class="ob-note">The learning numbers need supabase/mastery.sql run first.</p>'))
        # audit stage 2: is the content right? what learners reported, since the same date (supabase/reports.sql)
        st.markdown(tr("##### Reported problems"))
        try:
            r = st.session_state.coach_store.reports_summary(since)
        except (storage.StorageError, AttributeError) as e:
            st.html(tr('<p class="ob-note">Couldn\'t load the reports ({p0}). If they aren\'t set up yet, run supabase/reports.sql first.</p>', p0=escape(str(e))))
        else:
            rate = reports.per_hundred(r)
            rows = [("Reports", str(r["reports"]),
                     f"{rate} per 100 lessons passed" if rate is not None else "no lesson passed yet")]
            rows += [(reports.REASONS.get(k, k), str(v), "") for k, v in sorted(r["by_reason"].items(), key=lambda kv: -kv[1])]
            st.html('<dl class="ins-list">' + "".join(
                f'<div><dt>{escape(a)}</dt><dd>{escape(b)}<small>{escape(c)}</small></dd></div>' for a, b, c in rows)
                + "</dl>")
            if r["recent"]:
                st.html('<ul class="ins-reports">' + "".join(
                    f'<li><b>{escape(x.get("lesson_title") or "Lesson " + str(x.get("lesson_no")))}</b>'
                    f'<span>{escape(reports.REASONS.get(x["reason"], x["reason"]))} · '
                    f'{"a question" if x["kind"] == "question" else "the lesson"} · {escape(str(x.get("at", ""))[:10])}</span>'
                    + (f'<q>{escape(x["excerpt"][:180])}</q>' if x.get("kind") == "question" and x.get("excerpt") else "")
                    + (f'<small>“{escape(x["note"])}”</small>' if x.get("note") else "") + "</li>"
                    for x in r["recent"]) + "</ul>")
            st.html(tr('<p class="ob-note">Who reported isn\'t shown. A reported question no longer becomes a review '
                    "card for that learner.</p>"))
        # before inviting more people: did the AI keep up? (supabase/ai_health.sql; counts only)
        st.markdown(tr("##### AI waits"))
        try:
            h = st.session_state.coach_store.ai_health(since)
        except (storage.StorageError, AttributeError) as e:
            st.html(tr('<p class="ob-note">Couldn\'t load the AI numbers ({p0}). If they aren\'t set up yet, run supabase/ai_health.sql first.</p>', p0=escape(str(e))))
        else:
            answered, kinds, people = int(h.get("answered") or 0), h.get("by_kind") or {}, h.get("people") or {}
            asked = answered + int(kinds.get("busy") or 0) + int(kinds.get("failed") or 0)

            def met(kind, what):
                n = int(people.get(kind) or 0)
                return f"Nobody {what}" if not n else f"{n} {'person' if n == 1 else 'people'} {what}"
            waits = [("AI calls answered", str(answered), "", ""),
                     ("Too busy: told to try again", str(kinds.get("busy", 0)), metrics.share(int(kinds.get("busy") or 0), asked),
                      met("busy", "met it.") + " Many here mean the AI plan is too small."),
                     ("Failed", str(kinds.get("failed", 0)), metrics.share(int(kinds.get("failed") or 0), asked),
                      met("failed", "met it.")),
                     (f"Answered, but after more than {metrics.SLOW_S} s", str(kinds.get("slow", 0)),
                      metrics.share(int(kinds.get("slow") or 0), answered), met("slow", "waited that long."))]
            st.html('<dl class="ins-list">' + "".join(
                f'<div><dt>{escape(a)}{f"<small>{escape(d)}</small>" if d else ""}</dt>'
                f'<dd>{escape(b)}<small>{escape(c)}</small></dd></div>' for a, b, c, d in waits) + "</dl>")
            worst = sorted(h.get("days") or [], key=lambda x: -int(x.get("busy") or 0))[:3]
            if worst and int(worst[0].get("busy") or 0):
                st.html('<p class="ob-note">Busiest days: ' + ", ".join(
                    f"{escape(str(x['day']))} ({int(x.get('busy') or 0)} busy)" for x in worst if x.get("busy")) + ".</p>")

# ---------- Run the setup again (public site: admins, or GNOSIS_TEST_TOOLS=1) ----------
# For testing the setup on an account already in use. Nothing is deleted: her
# goals, lessons and records stay, and so do her turns (after what she chooses
# in the setup). Never in the personal app.
def rerun_setup() -> None:
    ui.refresh_settings()
    if ui.save_settings(settings.rerun(ui.config(), settings.now_iso())):
        for k in [k for k in st.session_state if k.startswith(("ob", "pick_", "acct_rerun"))]:
            del st.session_state[k]
        st.session_state.pop("acct_rerun_ask", None)


if auth.test_tools():
    with st.container(key="set_sec_rerun"):
        st.markdown(tr("#### Test the setup"))
        st.html(tr('<p class="ob-note">Opens the setup as a new learner sees it, on this account. Nothing is '
                "deleted: your goals, lessons and records stay, and what you choose in the setup comes first "
                "in your days.</p>"))
        if st.session_state.get("acct_rerun_ask"):
            with st.container(key="acct_rerun_confirm", horizontal=True):
                st.button(tr("Run the setup now"), key="acct_rerun_go", type="primary", on_click=rerun_setup)
                st.button(tr("Cancel"), key="acct_rerun_cancel", type="tertiary",
                          on_click=lambda: st.session_state.pop("acct_rerun_ask", None))
        else:
            st.button(tr("Run the setup again"), key="acct_rerun", type="secondary",
                      on_click=lambda: st.session_state.update(acct_rerun_ask=True))

# ---------- Your data (public): a copy of it all, or all of it gone ----------
DELETE_WARNING = N_("This permanently deletes your account and all your learning history. This can't be undone.")


def ask_delete() -> None:
    st.session_state.del_open = True


def cancel_delete() -> None:
    st.session_state.del_open = False
    st.session_state.del_confirm = ""


if auth.is_public():
    with st.container(key="set_sec_data"):
        st.markdown(tr("#### Your data"))
        # Her data is gathered when she asks for it, in this run (where who
        # she is is known: a deferred download runs on another thread, signed
        # in as no one, ISS-019), not on every click on this page (ISS-015).
        if st.session_state.pop("data_wanted", False):
            try:
                st.session_state.data_export = json.dumps(
                    st.session_state.coach_store.export_my_data(), ensure_ascii=False, indent=2, default=str)
            except storage.StorageError as e:
                st.html(tr('<p class="ob-note">Couldn\'t gather your data ({p0}). Try again in a moment.</p>', p0=escape(str(e))))
        with st.container(key="data_actions", horizontal=True, vertical_alignment="center"):
            if st.session_state.get("data_export") is None:
                st.button(tr("Download my data"), key="data_prepare",
                          on_click=lambda: st.session_state.update(data_wanted=True))
            else:
                st.download_button(tr("Save my data as a file"), st.session_state.data_export,
                                   file_name="gnosis-data.json", mime="application/json", key="data_download",
                                   on_click=lambda: st.session_state.pop("data_export", None))
            st.button(tr("Delete my account"), key="data_delete", type="tertiary", on_click=ask_delete)
        if st.session_state.get("del_open"):
            with st.container(key="del_confirm_box"):
                st.html(f'<p class="del-warn" role="alert">{escape(tr(DELETE_WARNING))}</p>')
                st.text_input(tr("Type DELETE to confirm"), key="del_confirm")
                with st.container(key="del_buttons", horizontal=True):
                    if st.button(tr("Delete everything"), key="del_go", type="primary",
                                 disabled=st.session_state.get("del_confirm", "").strip() != "DELETE"):
                        try:
                            st.session_state.coach_store.delete_my_account()
                        except storage.StorageError as e:
                            st.error(tr('Nothing was deleted ({e}). Try again in a moment.', e=e))
                        else:
                            for key in list(st.session_state.keys()):
                                del st.session_state[key]
                            auth._go(auth.signout_url(deleted=True))    # revoke the session, clear the cookie
                    st.button(tr("Cancel"), key="del_cancel", type="tertiary", on_click=cancel_delete)
