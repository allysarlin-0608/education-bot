"""Who is using the app, and whether they may.

APP_MODE (secrets or environment):
- "personal" (the default): one person's app, exactly as it has always been:
  the APP_PASSWORD gate, and one fixed user id (COACH_USER_ID, else "owner").
- "public": accounts with Supabase Auth — Google, or email and password (with
  email confirmation and password reset). Passwords go straight from this
  server to Supabase; they are never stored, logged or shown here.
  A person is their Supabase user id (a uuid), the same whichever way they
  sign in; Supabase links a Google sign-in to an existing account with the
  same verified email. While in beta only invited emails can make an account
  (a database hook refuses the rest; supabase/accounts.sql).

The session lives in HttpOnly cookies written by the server (routes.py,
session_cookie.py); here it is st.user, and the database is always asked as
that person (their access token), so row level security applies.

get_current_user_id() is the one answer to "whose data is this?"; storage.py
asks it on every call."""
import html
import logging
import json
import os
import re
import time

import streamlit as st
from streamlit.errors import StreamlitAPIException

from coach import appconfig, ui
from coach import i18n
from coach.i18n import N_, tr

logger = logging.getLogger("coach.auth")

PERSONAL, PUBLIC = "personal", "public"
MIN_PASSWORD = 7

SIGNIN_FAILED = N_("Sign-in didn't complete. Please try again.")
INVITE_ONLY = N_("This app is invite-only for now. Ask the person who shared it with you to add your email.")
NEUTRAL = N_("If an account can be created with this email, we've sent you a link. Check your inbox.")
NETWORK = N_("We couldn't reach the sign-in service. Check your connection and try again.")
PASSWORD_RULE = N_("At least {n} characters, with letters and numbers.")
PASSWORD_PROBLEM = N_("Use at least {n} characters, with at least one letter and one number.")

NOTES = {   # ?auth=… / ?auth_error=… left by routes.py, shown once
    "signed_out": N_("You've signed out."),
    "deleted": N_("Your account and all your learning history have been deleted."),
    "google": SIGNIN_FAILED,
    "link": N_("This link has expired or has already been used. You can ask for a new one below."),
    "link_unknown": N_("We couldn't finish that link here. If you were confirming your email, "
                       "try signing in; if you were resetting your password, ask for a new link."),
    "expired": N_("That took too long. Please sign in again."),
    "network": NETWORK,
}
ERRORS = {  # supa_auth.AuthError codes → what the person reads
    "invalid_credentials": N_("That email and password don't match. Try again, or reset your password."),
    "email_not_confirmed": N_("Please confirm your email first — the link is in your inbox."),
    "weak_password": PASSWORD_PROBLEM,
    "invalid_email": N_("Enter a valid email address."),
    "rate_limited": N_("Too many attempts. Please wait a few minutes and try again."),
    "not_invited": INVITE_ONLY,
    "session_expired": N_("Your session has ended. Please sign in again."),
    "network": NETWORK,
    "failed": N_("Something went wrong. Please try again."),
}


def mode() -> str:
    return PUBLIC if appconfig.get_setting("APP_MODE").strip().lower() == PUBLIC else PERSONAL


def is_public() -> bool:
    return mode() == PUBLIC


def test_tools() -> bool:
    """Tools for testing the site on an account in use (Account → Test the
    setup): on the public site, for admins, or for everyone with
    GNOSIS_TEST_TOOLS=1 (a test deployment). Never in the personal app."""
    return is_public() and (is_admin() or os.environ.get("GNOSIS_TEST_TOOLS") == "1")


def identity():
    """The signed-in person (st.user, from the session cookie), or None.
    Without a "sub" (their user id) there is no one signed in."""
    from coach import session_cookie
    try:
        user = st.user
        if not user.get("is_logged_in") or user.get(session_cookie.MARK) != session_cookie.MARK_VERSION:
            return None          # no one, or a cookie this app didn't make (e.g. an old st.login one)
        sub = user.get("sub")
    except StreamlitAPIException:  # Streamlit's sign-in not set up here: no one is signed in
        return None
    if not sub:
        return None
    email = str(user.get("email") or "").strip().lower()
    return {"sub": str(sub), "email": email, "name": str(user.get("name") or email.split("@")[0]),
            "picture": str(user.get("picture") or ""), "exp": int(user.get("exp") or 0),
            "recovery": bool(user.get("recovery"))}


def access_token():
    """The signed-in person's access token (for the database), or None."""
    try:
        return st.user.tokens.get("access") if st.user.get("is_logged_in") else None
    except StreamlitAPIException:  # (as above)
        return None


def get_current_user_id():
    """Whose data this session reads and writes. personal: the one fixed id;
    public: the signed-in person's user id, or None when no one is signed in."""
    if not is_public():
        return ui.personal_user_id()
    who = identity()
    return who["sub"] if who else None


def is_admin() -> bool:
    """May manage invitations (and has no daily AI limit): their email is in
    the app_admins table. Asked once per session."""
    who = identity() if is_public() else None
    if not who:
        return False
    cache = st.session_state.setdefault("auth_admin", {})
    if who["sub"] not in cache:
        from coach import storage
        store = st.session_state.get("coach_store")
        if store is None:
            return False                     # (no store yet: not cached, asked again once there is)
        try:
            cache[who["sub"]] = bool(store.is_admin(who["email"]))
        except storage.StorageError:
            return False                     # not cached: asked again next time
    return cache[who["sub"]]


# ---------------------------------------------------------------- navigation
LEAVE_FRAME = "a.si-google, a.si-plain, a.acct-out, a.si-continue"
# May window w send the whole browser window elsewhere? Not from a sandboxed
# frame without allow-top-navigation: Streamlit Cloud's frame (since late 2026)
# lets the app open new tabs but not leave the frame. (A frame we can't look
# into is taken to allow it, as before.)
CAN_TOP = ("function(w){try{const f=w.frameElement;if(!f)return true;const s=f.getAttribute('sandbox');"
           "return s===null||s.indexOf('allow-top-navigation')>=0;}catch(e){return true;}}")
# Where the frame can't leave: ask the address here (its cookie is set or
# cleared by the answer), then reload the frame so the app reads it.
STAY = "function(u,w){fetch(u,{credentials:'include'}).catch(function(){}).finally(function(){w.location.reload();});}"


def _raw(markup: str) -> None:
    """Our own markup for links that leave the app (Google, sign out…).

    On Streamlit Cloud the app runs in a frame, and a script can't send the
    whole window elsewhere (Safari refuses: our scripts run with fewer
    rights than the page). A plain link can, when it says target="_top"; the
    sanitizer drops target=, so one small script (installed once per page)
    puts it back on these links and lets the browser follow them itself.
    The Google button also shows that it's working; if the window hasn't
    left after a few seconds, it offers the same link in a new tab.
    Never pass it anything unescaped."""
    st.html(markup)
    st.html("<script>(function(){"
            "const docs=[document];try{if(window.parent&&window.parent.document!==document)docs.push(window.parent.document)}catch(e){}"
            f"const SEL={json.dumps(LEAVE_FRAME)};const canTop={CAN_TOP};const stay={STAY};"
            "const want=a=>canTop(a.ownerDocument.defaultView)?'_top':(a.classList.contains('si-google')?'_blank':'_self');"
            "const mark=d=>d.querySelectorAll(SEL).forEach(a=>{const t=want(a);if(a.getAttribute('target')!==t)a.setAttribute('target',t);});"
            "for(const d of docs){mark(d);if(d.__gnLeave)continue;d.__gnLeave=true;"
            "new MutationObserver(()=>mark(d)).observe(d.body||d.documentElement,{childList:true,subtree:true});"
            "d.addEventListener('click',function(e){"
            "const a=e.target.closest&&e.target.closest(SEL);if(!a)return;"
            "if(!canTop(a.ownerDocument.defaultView)){"   # a frame that can't leave:
            "if(a.classList.contains('si-google')){a.setAttribute('target','_blank');a.setAttribute('rel','noopener');return;}"   # Google in a new tab
            "e.preventDefault();stay(a.href,a.ownerDocument.defaultView);return;}"   # sign out / continue: here, then reload
            "a.setAttribute('target','_top');"            # the browser follows it (no preventDefault)
            "if(!a.classList.contains('si-google'))return;"
            "a.classList.add('is-busy');const t=a.querySelector('span');const was=t?t.textContent:'';"
            "if(t)t.textContent='Opening Google\u2026';"
            "setTimeout(function(){if(!a.isConnected)return;a.classList.remove('is-busy');if(t)t.textContent=was;"
            "if(a.parentElement&&!a.parentElement.querySelector('.si-newtab')){"
            "const n=a.ownerDocument.createElement('p');n.className='si-note si-newtab';"
            "n.textContent='If Google didn\u2019t open, ';"
            "const l=a.ownerDocument.createElement('a');l.href=a.href;l.target='_blank';l.rel='noopener';"
            "l.textContent='open it in a new tab';n.appendChild(l);n.appendChild(a.ownerDocument.createTextNode('.'));"
            "a.parentElement.insertBefore(n,a.nextSibling);}},4000);"
            "},true);}})();</script>",
            unsafe_allow_javascript=True)


def _go(url: str) -> None:
    """Send the whole window (not just the app's frame) to url; inside a frame
    that may not leave (Streamlit Cloud's), ask url from the frame and reload it."""
    st.html(f"<script>(function(u){{const canTop={CAN_TOP};const stay={STAY};"
            f"if(canTop(window))(window.top||window).location.replace(u);else stay(u,window);}})({json.dumps(url)});</script>",
            unsafe_allow_javascript=True)
    _raw(f'<p class="si-note">{tr("Continuing…")} <a class="si-continue" href="{html.escape(url)}">{tr("Continue")}</a></p>')
    st.stop()


def _routes_base() -> str:
    from coach import session_cookie
    return session_cookie.routes_base()


def signout_url(deleted: bool = False) -> str:
    return f"{_routes_base()}/auth/signout" + ("?why=deleted" if deleted else "")


def _take_note() -> None:
    """Move ?auth=… / ?auth_error=… into the session and out of the address."""
    for key in ("auth", "auth_error"):
        value = st.query_params.get(key)
        if value:
            st.session_state.auth_note = (key, value)
            del st.query_params[key]


def _reload_for_fresh_session(why: str) -> None:
    """The access token is about to expire (or was refused): reload the page
    so the server renews the session (routes.RefreshSession) — at most once a
    minute per browser tab (remembered in the tab, since a reload starts a new
    session here). If that didn't help, say so, with a way out, instead of
    reloading again."""
    logger.warning("session needs renewing (%s); reloading the page once", why)
    st.html(f"<script>(function(){{const canTop={CAN_TOP};const w=canTop(window)?(window.top||window):window;let t=0;"
            "try{t=+w.sessionStorage.getItem('gnRenewAt')||0}catch(e){}"
            "if(Date.now()-t>60000){try{w.sessionStorage.setItem('gnRenewAt',String(Date.now()))}catch(e){}"
            "w.location.reload();}})();</script>", unsafe_allow_javascript=True)
    with st.container(key="signin"):
        st.html(tr('<p class="si-title">GNOSIS</p>'
                '<p class="si-lede">Your session needs to be renewed. If this page doesn\'t refresh by itself, '
                'sign out and sign in again.</p>'))
        _raw(f'<a class="si-plain" href="{html.escape(signout_url())}">' + tr("Sign out") + "</a>")
    st.stop()


# ---------------------------------------------------------------- the sign-in page
def password_ok(password: str) -> bool:
    """The same rule Supabase enforces (Auth → Email: minimum 7, letters and
    digits); checked here first only to say so sooner."""
    return (len(password) >= MIN_PASSWORD and any(c.isalpha() for c in password)
            and any(c.isdigit() for c in password))


EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _valid_email(e: str) -> bool:
    return bool(EMAIL_RE.match(e)) and len(e) <= 254


def _view(name: str) -> None:
    st.session_state.auth_view = name
    st.session_state.pop("auth_problem", None)
    if name == "resend" and st.session_state.get("auth_resend_email"):
        st.session_state.rs_email = st.session_state.auth_resend_email


FORM_KEYS = {"signin": ("si_email", "si_password"), "signup": ("su_email", "su_password", "su_confirm"),
             "forgot": ("fp_email",), "resend": ("rs_email",), "reset": ("rp_password", "rp_confirm")}


def _queue(action: str) -> None:
    """A form was sent: take what was typed and note what to do; the next run
    shows the button as busy while it's done, so it can't be sent twice. The
    values (a password included) live only until that run has used them."""
    st.session_state.auth_pending = (action, {k: str(st.session_state.get(k) or "") for k in FORM_KEYS[action]})
    st.session_state.pop("auth_problem", None)


def _form_values(*keys) -> list:
    sent = st.session_state.get("auth_sent", {})
    return [sent.get(k, "") for k in keys]


def _forget_passwords() -> None:
    st.session_state.pop("auth_sent", None)
    for k in ("si_password", "su_password", "su_confirm", "rp_password", "rp_confirm"):
        st.session_state.pop(k, None)


def _browser():
    from coach import session_cookie
    return session_cookie.browser_key(st.context.cookies)


def _signed_in(session: dict, **flags) -> None:
    """A session from Supabase: hand it to the server to become the cookie."""
    from coach import routes, supa_auth
    _forget_passwords()
    url = routes.handoff(supa_auth.profile(session["user"]), session, _browser(), **flags)
    _go(url)


def _run(action: str) -> None:
    """Do what a form asked (called while the page shows it as busy)."""
    from coach import routes, supa_auth
    problem, done = None, None
    try:
        if action == "signin":
            email, password = _form_values("si_email", "si_password")
            email = email.strip().lower()
            if not _valid_email(email):
                problem = ERRORS["invalid_email"]
            elif not password:
                problem = N_("Enter your password.")
            else:
                session = supa_auth.sign_in(email, password)
                _signed_in(session)
        elif action == "signup":
            email, password, confirm = _form_values("su_email", "su_password", "su_confirm")
            email = email.strip().lower()
            if not _valid_email(email):
                problem = ERRORS["invalid_email"]
            elif not password_ok(password):
                problem = PASSWORD_PROBLEM
            elif password != confirm:
                problem = N_("The passwords don't match.")
            else:
                supa_auth.sign_up(email, password, *routes.email_flow("signup"))
                done = "sent"
        elif action == "forgot":
            (email,) = _form_values("fp_email")
            email = email.strip().lower()
            if not _valid_email(email):
                problem = ERRORS["invalid_email"]
            else:
                supa_auth.request_reset(email, *routes.email_flow("recovery"))
                done = "sent"
        elif action == "resend":
            (email,) = _form_values("rs_email")
            email = email.strip().lower()
            if not _valid_email(email):
                problem = ERRORS["invalid_email"]
            else:
                supa_auth.resend_confirmation(email, *routes.email_flow("signup"))
                done = "sent"
    except supa_auth.AuthError as e:
        if e.code == "not_invited":
            done = "invite"
        elif e.code == "exists" or (action in ("signup", "forgot", "resend") and e.code == "failed"):
            done = "sent"            # never say whether an email is registered
        else:
            problem = ERRORS.get(e.code, ERRORS["failed"])
            if e.code == "email_not_confirmed":
                st.session_state.auth_resend_email = _form_values("si_email")[0].strip().lower()
                st.session_state.auth_unconfirmed = True
    _forget_passwords()
    if done:
        _view(done)
    elif problem:
        st.session_state.auth_problem = problem


def _google_button(busy: bool) -> None:
    href = html.escape(f"{_routes_base()}/auth/google")
    _raw(f'<a class="si-google{" is-off" if busy else ""}" href="{href}"><span>' + tr("Continue with Google") + "</span></a>")
    st.html(tr('<p class="si-or"><span>or</span></p>'))


def _note_line() -> None:
    note = st.session_state.pop("auth_note", None)
    if note and note[1] in NOTES:
        st.html(f'<p class="si-note" role="status">{html.escape(tr(NOTES[note[1]]))}</p>')
        if note[1] in ("link", "link_unknown"):
            st.session_state.auth_link_expired = True
    problem = st.session_state.get("auth_problem")
    if problem:
        st.html(f'<p class="si-note si-problem" role="alert">{html.escape(tr(problem, n=MIN_PASSWORD))}</p>')


def _switch(label: str, to: str, key: str, busy: bool) -> None:
    st.button(label, key=key, type="tertiary", on_click=_view, args=(to,))


def login_page() -> None:
    """Sign in / Create an account / Forgot password / Resend confirmation,
    in the app's own quiet style."""
    if st.session_state.get("auth_note") == ("auth", "invite"):      # came back from Google, not invited
        st.session_state.pop("auth_note")
        _view("invite")
    view = st.session_state.get("auth_view", "signin")
    pending = st.session_state.get("auth_pending")
    st.html(i18n.page_html(), unsafe_allow_javascript=True)
    busy = bool(pending)
    # an editorial entrance: the house's name and what it is, beside the way in
    from coach import core as _core, settings as _settings
    statement, door = st.columns([1.25, 1], gap="large", vertical_alignment="center")
    with statement:
        st.html('<section class="si-hall"><p class="mh-k">' + tr("A private library of knowledge") + '</p>'
                '<h1 class="si-brand">GNOSIS</h1><p class="si-hall-lede">'
                + tr("Philosophy, the cosmos, markets, craft and mathematics: a little every day, "
                     "from first ideas to real depth.") + '</p><ol class="si-rooms">'
                + "".join(f"<li><span>{k:02d}</span>{html.escape(tr(_core.TOPICS[t]))}</li>"
                          for k, t in enumerate(_settings.SUBJECTS, start=1) if t in _core.TOPICS)
                + "</ol></section>")
    with door, st.container(key="signin"):
        st.html(tr('<p class="si-title">GNOSIS</p><p class="si-lede">Learn a little every day.</p>'))
        with st.container(key="si_lang"):
            ui.language_picker("si_language", save=False)      # (kept with her preferences once she's in)
        if view == "sent":
            st.html(f'<p class="si-note" role="status">{html.escape(tr(NEUTRAL))}</p>')
            _switch(tr("Back to sign in"), "signin", "si_back", busy)
        elif view == "invite":
            st.html(f'<p class="si-note" role="status">{html.escape(tr(INVITE_ONLY))}</p>')
            _switch(tr("Back to sign in"), "signin", "si_back", busy)
        elif view in ("signin", "signup"):
            _google_button(busy)
            _note_line()
            if view == "signin":
                with st.form("si_form", border=False, enter_to_submit=True):
                    st.text_input(tr("Email"), key="si_email", autocomplete="email")
                    st.text_input(tr("Password"), key="si_password", type="password",
                                  autocomplete="current-password")
                    st.form_submit_button(tr("Signing in…") if busy else tr("Sign in"), type="primary",
                                          on_click=_queue, args=("signin",), disabled=busy,
                                          use_container_width=True)
                with st.container(key="si_links", horizontal=True):
                    _switch(tr("Forgot password?"), "forgot", "si_to_forgot", busy)
                    _switch(tr("Create an account"), "signup", "si_to_signup", busy)
                if st.session_state.get("auth_unconfirmed") or st.session_state.get("auth_link_expired"):
                    _switch(tr("Resend confirmation email"), "resend", "si_to_resend", busy)
            else:
                with st.form("su_form", border=False, enter_to_submit=True):
                    st.text_input(tr("Email"), key="su_email", autocomplete="email")
                    st.text_input(tr("Password"), key="su_password", type="password",
                                  autocomplete="new-password")
                    st.html(f'<p class="si-rule">{tr(PASSWORD_RULE, n=MIN_PASSWORD)}</p>')
                    st.text_input(tr("Confirm password"), key="su_confirm", type="password",
                                  autocomplete="new-password")
                    st.form_submit_button(tr("Creating your account…") if busy else tr("Create account"), type="primary",
                                          on_click=_queue, args=("signup",), disabled=busy,
                                          use_container_width=True)
                with st.container(key="si_links", horizontal=True):
                    st.html(tr('<p class="si-hint">Already have an account?</p>'))
                    _switch(tr("Sign in"), "signin", "si_to_signin", busy)
        else:   # forgot / resend
            forgot = view == "forgot"
            _note_line()
            st.html('<p class="si-hint">' + (tr("Enter your email and we'll send you a link to set a new password.")
                                             if forgot else tr("Enter your email and we'll send the confirmation link again."))
                    + "</p>")
            with st.form("fp_form" if forgot else "rs_form", border=False, enter_to_submit=True):
                st.text_input(tr("Email"), key="fp_email" if forgot else "rs_email", autocomplete="email")
                label = (tr("Send reset link") if forgot else tr("Resend confirmation email"))
                st.form_submit_button(tr("Sending…") if busy else label, type="primary", on_click=_queue,
                                      args=("forgot" if forgot else "resend",), disabled=busy,
                                      use_container_width=True)
            _switch(tr("Back to sign in"), "signin", "si_back", busy)
    if pending:
        action, st.session_state.auth_sent = st.session_state.pop("auth_pending")
        _run(action)
        st.rerun()
    st.stop()


def reset_password_page(who: dict) -> None:
    """Arrived from a password-reset link: choose a new password first."""
    from coach import routes, supa_auth
    pending = st.session_state.get("auth_pending")
    busy = bool(pending) and pending[0] == "reset"
    with st.container(key="signin"):
        st.html(tr('<p class="si-title">GNOSIS</p><p class="si-lede">Set a new password for {p0}.</p>', p0=html.escape(who["email"])))
        _note_line()
        with st.form("rp_form", border=False, enter_to_submit=True):
            st.text_input(tr("New password"), key="rp_password", type="password", autocomplete="new-password")
            st.html(f'<p class="si-rule">{tr(PASSWORD_RULE, n=MIN_PASSWORD)}</p>')
            st.text_input(tr("Confirm new password"), key="rp_confirm", type="password",
                          autocomplete="new-password")
            st.form_submit_button(tr("Saving…") if busy else tr("Save new password"), type="primary", on_click=_queue,
                                  args=("reset",), disabled=busy, use_container_width=True)
    if busy:
        st.session_state.auth_sent = st.session_state.pop("auth_pending")[1]
        password, confirm = _form_values("rp_password", "rp_confirm")
        _forget_passwords()
        if not password_ok(password):
            st.session_state.auth_problem = PASSWORD_PROBLEM
        elif password != confirm:
            st.session_state.auth_problem = N_("The passwords don't match.")
        else:
            try:
                supa_auth.set_password(access_token(), password)
            except supa_auth.AuthError as e:
                st.session_state.auth_problem = ERRORS.get(e.code, N_("Your password wasn't changed. Please try again."))
            else:
                st.session_state.pop("auth_problem", None)
                _go(routes.handoff(None, None, _browser(), note="auth=password_set", recovery=False))
        st.rerun()
    st.stop()


def invite_only_page() -> None:
    with st.container(key="signin"):
        st.html(tr('<p class="si-title">GNOSIS</p><p class="si-lede">{p0}</p>', p0=html.escape(tr(INVITE_ONLY))))
        _raw(f'<a class="si-plain" href="{html.escape(signout_url())}">' + tr("Sign out") + "</a>")
    st.stop()


def gate(store) -> None:
    """public: no one signed in → the sign-in page; signed in from a reset
    link → set a new password; signed in but not invited (or no longer) →
    the invitation message, and nothing is written; invited → their users
    row is made (first time) or touched (once a session), and the app goes
    on. personal: the password, as always."""
    if not is_public():
        ui.require_password()
        return
    _take_note()
    who = identity()
    if who is None:
        login_page()
    if who["exp"] and who["exp"] - time.time() < 120:
        _reload_for_fresh_session(f"expires in {int(who['exp'] - time.time())} s")
    if who["recovery"]:
        reset_password_page(who)
    note = st.session_state.pop("auth_note", None)
    if note == ("auth", "password_set"):
        st.toast(tr("Your password has been updated."))
    elif note == ("auth", "confirmed"):
        st.toast(tr("Your email is confirmed. Welcome."))
    from coach import storage
    try:
        allowed = is_admin() or store.is_invited(who["email"])
    except storage.StorageError as e:
        if e.status == 401:
            _reload_for_fresh_session(f"the database refused the session: {e.detail[:200]}")
        st.error(tr("Couldn't check your invitation ({e}). Refresh the page in a moment to try again.", e=e))
        st.stop()
    if not allowed:
        invite_only_page()
    if st.session_state.get("auth_touched") != who["sub"]:
        try:
            store.touch_user(who["email"], who["name"], who["picture"])
        except storage.StorageError as e:
            st.error(tr("Couldn't sign you in ({e}). Refresh the page in a moment to try again.", e=e))
            st.stop()
        st.session_state.auth_touched = who["sub"]


def account_menu() -> None:
    """At the right end of the bar (public only): who is signed in, Settings,
    and Sign out."""
    who = identity()
    if not who:
        return
    initial = (who["name"] or who["email"] or "?")[:1].upper()
    # it tracks open/closed so that choosing Settings (another page) closes it
    # instead of leaving it open over that page (gnosis.py closes it on a page change)
    with st.popover(initial, key="account_menu", on_change="rerun"):
        pic = (f'<img class="acct-pic" src="{html.escape(who["picture"])}" alt="" referrerpolicy="no-referrer">'
               if who["picture"].startswith("https://") else "")
        st.html(f'<div class="acct-who">{pic}<div><p class="acct-name">{html.escape(who["name"])}</p>'
                f'<p class="acct-email">{html.escape(who["email"])}</p></div></div>')
        st.page_link("views/account.py", label=tr("Account"), icon=":material/person:")
        st.page_link("views/settings.py", label=tr("Learning plan"), icon=":material/tune:")
        _raw(f'<a class="acct-out" href="{html.escape(signout_url())}">' + tr("Sign out") + "</a>")
