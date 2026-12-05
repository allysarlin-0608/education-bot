"""Research & Development (coach/research.py): her projects kept in her
preferences, and assessments, certificates and portfolio read from what is
already kept, never stored apart from it."""
from datetime import date

from coach import prefs, research

DAY = date(2026, 12, 5)


def test_a_project_is_created_changed_logged_and_removed():
    p = research.new_project("  Stoics and emperors  ", "Why Rome?", ["philosophy"], DAY)
    assert p["title"] == "Stoics and emperors" and p["status"] == "idea" and not p["published"]
    ps = research.changed([p], p["id"], DAY, status="active", published=True)
    assert ps[0]["status"] == "active" and ps[0]["published"]
    ps = research.with_note(ps, p["id"], "Read Marcus Aurelius, book 2.", DAY)
    assert ps[0]["notes"] == [{"date": "2026-12-05", "text": "Read Marcus Aurelius, book 2."}]
    assert research.with_note(ps, p["id"], "   ", DAY) == ps, "an empty note adds nothing"
    assert research.without(ps, p["id"]) == []


def test_stored_projects_are_checked_and_kept_with_her_preferences():
    good = research.new_project("A", "", [], DAY)
    row = {"projects": [good, good, {"id": ""}, "junk", dict(good, id="x2", status="weird", title="")]}
    kept = prefs.normalize(row)["projects"]
    assert [p["id"] for p in kept] == [good["id"], "x2"], "one of each; the malformed dropped"
    assert kept[1]["status"] == "idea" and kept[1]["title"] == "Untitled project"
    assert prefs.normalize({})["projects"] == []


def _log():
    return {"entries": [{"date": "2026-12-01", "topic": "philosophy", "lessons": [
        {"n": 1, "title": "Questions", "unit": "What philosophy is", "completed": True, "passed_on": "2026-12-01",
         "quiz": {"attempts": 2, "best": 90, "score": 90}},
        {"n": 5, "title": "Why study it", "unit": "What philosophy is", "completed": True,
         "quiz": {"attempts": 1, "best": 70, "score": 70},
         "unit_check": {"attempts": 1, "best": 85, "passed_on": "2026-12-02", "last_on": "2026-12-02"}}]}]}


CAP = {"brief": {"title": "A Stoic week", "task": "t", "steps": ["a", "b"], "rubric": []}, "work": "My essay",
       "at": "2026-12-03", "tries": 1,
       "feedback": {"criteria": [{"criterion": "c", "level": "met", "why": ""}, {"criterion": "d", "level": "met", "why": ""}],
                    "overall": "", "next": ""}}


def test_assessments_gather_every_check_newest_first():
    rows = research.assessments(_log(), {"capstones": {"g1": CAP}, "diag": {}})
    kinds = [r["kind"] for r in rows]
    assert kinds[0] == "capstone" and kinds.count("quiz") == 2 and "unit" in kinds
    quiz70 = next(r for r in rows if r["kind"] == "quiz" and r["score"] == 70)
    assert quiz70["passed"], "a lesson she completed counts as passed"
    s = research.assessment_summary(rows)
    assert s["count"] == 4 and s["kinds"]["unit"] == 1 and s["average"] == round((90 + 70 + 85 + 100) / 4)


def test_certificates_are_earned_from_her_record_not_stored():
    certs = research.certificates(_log(), {"capstones": {"g1": CAP, "g2": dict(CAP, feedback=None)}}, [])
    assert {c["kind"] for c in certs} == {"unit", "capstone"}
    assert next(c for c in certs if c["kind"] == "unit")["title"] == "What philosophy is"
    weak = dict(CAP, feedback=dict(CAP["feedback"], criteria=[{"criterion": "c", "level": "not_yet", "why": ""}]))
    assert not [c for c in research.certificates({"entries": []}, {"capstones": {"g": weak}}, []) if c["kind"] == "capstone"]


def test_the_portfolio_shows_only_what_she_chose_and_capstones_handed_in():
    shown = dict(research.new_project("Shown", "q", [], DAY), published=True)
    hidden = research.new_project("Hidden", "q", [], DAY)
    work = research.portfolio({"projects": [shown, hidden], "capstones": {"g1": CAP}})
    assert [w["title"] for w in work] == ["Shown", "A Stoic week"]
