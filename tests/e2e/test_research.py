"""Research & Development and the three areas: a research project from
start to portfolio and back out, assessments and certificates from her
record, the topics index, and the profile's ways into each."""
import itertools
import time

import flows
from conftest import covers

_n = itertools.count()


def person(app, pages, width=1440):
    p = pages(width=width)
    flows.sign_in(p, app, email=f"rd{next(_n)}-{int(time.time() * 1000)}@example.com")
    flows.onboard(p, subjects=("Philosophy", "Astronomy"))
    return p


def body(p):
    return p.page.evaluate("document.body.innerText")


def test_a_research_project_from_idea_to_portfolio(public_app, pages):
    covers("W-research-rs_make", "W-research-rs_new_title", "W-research-rs_new_q", "W-research-rs_new_topics",
           "W-research-rs_create", "W-research-rs_stage", "W-research-rs_note", "W-research-today_s_note",
           "W-research-add_to_the_log", "W-research-rs_src", "W-research-rs_sum", "W-research-rs_pub",
           "W-research-rs_save", "W-research-rs_pick", "W-research-rs_cancel", "W-research-delete_this_project",
           "W-research-rs_del", "W-portfolio-pf_new", "W-portfolio-pf_research", "W-topnav-nav")
    app = public_app
    p = person(app, pages)
    flows.menu(p, "Portfolio")
    assert flows.wait_text(p.page, "Your finished thinking", 15)
    flows.button(p, "Start a research project")
    assert flows.wait_text(p.page, "Start a project", 15, ci=True) and "/research" in p.page.url
    flows.button(p, "Create project")
    assert flows.wait_text(p.page, "Give it a working title first.", 10), "no title: said, nothing made"
    p.page.get_by_label("Working title").fill("Stoics and emperors")
    p.page.get_by_label("The question it asks").fill("Why did Stoicism appeal to Roman emperors?")
    p.page.keyboard.press("Tab")
    flows.button(p, "Create project")
    assert flows.wait_text(p.page, "Research log", 15, ci=True)
    p.page.get_by_role("radio", name="In progress").or_(p.page.get_by_role("button", name="In progress")).first.click()
    flows.idle(p.page)
    assert flows.wait_text(p.page, "1 in progress", 10)
    p.page.get_by_placeholder("What you read, tried or found today…").fill("Read Meditations, book 2.")
    flows.button(p, "Add to the log")
    assert flows.wait_text(p.page, "Read Meditations, book 2.", 10)
    p.page.get_by_label("One per line: a book, an article, a link").fill("Marcus Aurelius, Meditations")
    p.page.get_by_label("What you found, in a paragraph").fill("Duty and the inner citadel.")
    p.page.get_by_text("Show in my portfolio").click()
    flows.idle(p.page)
    flows.button(p, "Save changes")
    flows.idle(p.page)
    # a second project, started and then left
    flows.button(p, "New project", exact=False)
    flows.button(p, "Cancel")
    p.page.get_by_role("button", name="Stoics and emperors").first.click()
    flows.idle(p.page)
    # it is kept: a refresh shows it, and the portfolio shows it
    p.page.reload()
    flows.idle(p.page)
    assert flows.wait_text(p.page, "Read Meditations, book 2.", 20), "saved with her preferences"
    flows.menu(p, "Portfolio")
    assert flows.wait_text(p.page, "Duty and the inner citadel.", 15)
    flows.button(p, "Open Research")
    p.page.get_by_text("Delete this project").click()
    flows.button(p, "Delete project")
    assert flows.wait_text(p.page, "Start a project", 15, ci=True) and "Stoics and emperors" not in body(p)


def test_assessments_certificates_topics_and_profile(public_app, pages):
    covers("W-assessments-as_today", "W-certificates-ce_today", "W-topics-tp_q", "W-topics-tp_open",
           "W-subjects-sc_topics", "W-account-pf_go", "W-topnav-home", "W-assessments-as_kind")
    app = public_app
    p = person(app, pages)
    flows.menu(p, "Assessments")
    assert flows.wait_text(p.page, "Your results will be gathered here", 15)
    flows.button(p, "Go to today's lesson")
    assert flows.wait_text(p.page, "Start this lesson", 20)
    flows.menu(p, "Certificates")
    assert flows.wait_text(p.page, "Take its unit check", 15)
    flows.button(p, "Go to today's lesson")
    flows.menu(p, "Subjects")
    flows.button(p, "Every topic, in one index", exact=False)
    assert flows.wait_text(p.page, "Topics", 15, ci=True) and "/topics" in p.page.url
    p.page.get_by_placeholder("e.g. ethics, galaxies, compound interest").fill("galax")
    p.page.keyboard.press("Enter")
    flows.idle(p.page)
    assert flows.wait_text(p.page, "Astronomy", 10, ci=True) and "Socrates" not in body(p)
    p.page.get_by_role("button", name="Open the learning map", exact=False).first.click()
    flows.idle(p.page)
    assert "/course" in p.page.url
    flows.menu(p, "Account")
    assert flows.wait_text(p.page, "Lessons passed", 15)
    p.page.get_by_role("button", name="Certificates").first.click()
    flows.idle(p.page)
    assert "/certificates" in p.page.url
    flows.go(p, app, "Today")
    assert flows.wait_text(p.page, "Start this lesson", 20)


def test_the_bar_fits_a_phone_and_marks_the_area(public_app, pages):
    app = public_app
    p = person(app, pages, width=390)
    flows.open_app(p, app, "/research")
    box = p.page.locator('[data-testid="stLayoutWrapper"]:has(> .st-key-topnav)').bounding_box()
    assert box["x"] >= 0 and box["x"] + box["width"] <= 390, box
    assert p.page.locator('#nav-area[data-area="research"]').count() == 1
