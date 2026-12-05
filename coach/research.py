"""Research & Development: her own projects, every assessment she has
taken, the certificates she has earned, and the work she shows.

Nothing here needs a new table. Projects are kept in her preferences row
(learner_prefs, prefs["projects"]), like her capstones; assessments,
certificates and the portfolio are read from what is already kept (her
learning record and her preferences), so they can never disagree with it.

Pure functions: the shapes, checked, and what is derived from them."""
import uuid
from datetime import date

STATUSES = ("idea", "active", "done")
MAX_PROJECTS = 40
MAX_NOTES = 200
TITLE_MAX, QUESTION_MAX, NOTE_MAX, SOURCE_MAX, SUMMARY_MAX = 120, 600, 4000, 300, 2000
CAPSTONE_PASS = 0.75          # a capstone whose feedback meets three quarters of its rubric earns its certificate


def _text(v, limit: int) -> str:
    return v.strip()[:limit] if isinstance(v, str) else ""


def _day(v) -> str:
    try:
        return v[:10] if isinstance(v, str) and date.fromisoformat(v[:10]) else ""
    except ValueError:
        return ""


# ---------------------------------------------------------------- projects
def new_project(title: str, question: str, topics, today: date) -> dict:
    """A project as she starts it: a working title and the question it asks."""
    return {"id": uuid.uuid4().hex[:10], "title": _text(title, TITLE_MAX) or "Untitled project",
            "question": _text(question, QUESTION_MAX), "status": "idea",
            "topics": [str(t)[:60] for t in (topics or [])][:6], "notes": [], "sources": [],
            "summary": "", "published": False, "created": today.isoformat(), "updated": today.isoformat()}


def parse_project(data):
    if not isinstance(data, dict) or not isinstance(data.get("id"), str) or not data["id"].strip():
        return None
    notes = []
    for n in data.get("notes") or []:
        if isinstance(n, dict) and _text(n.get("text"), NOTE_MAX):
            notes.append({"date": _day(n.get("date")), "text": _text(n["text"], NOTE_MAX)})
    sources = [_text(s, SOURCE_MAX) for s in data.get("sources") or [] if _text(s, SOURCE_MAX)]
    return {"id": data["id"][:20], "title": _text(data.get("title"), TITLE_MAX) or "Untitled project",
            "question": _text(data.get("question"), QUESTION_MAX),
            "status": data["status"] if data.get("status") in STATUSES else "idea",
            "topics": [str(t)[:60] for t in data.get("topics") or [] if isinstance(t, str)][:6],
            "notes": notes[-MAX_NOTES:], "sources": sources[:60],
            "summary": _text(data.get("summary"), SUMMARY_MAX), "published": data.get("published") is True,
            "created": _day(data.get("created")), "updated": _day(data.get("updated"))}


def parse_projects(data) -> list:
    if not isinstance(data, list):
        return []
    out = [p for p in (parse_project(x) for x in data[:MAX_PROJECTS]) if p]
    seen, kept = set(), []
    for p in out:                    # one of each (a project saved twice from two tabs)
        if p["id"] not in seen:
            seen.add(p["id"])
            kept.append(p)
    return kept


def find(projects: list, pid: str):
    return next((p for p in projects if p["id"] == pid), None)


def changed(projects: list, pid: str, today: date, **fields) -> list:
    """The projects with one of them changed (a new list: what is saved)."""
    out = []
    for p in projects:
        if p["id"] == pid:
            p = dict(p, **fields, updated=today.isoformat())
        out.append(p)
    return parse_projects(out)


def with_note(projects: list, pid: str, text: str, today: date) -> list:
    p = find(projects, pid)
    if p is None or not _text(text, NOTE_MAX):
        return projects
    return changed(projects, pid, today, notes=p["notes"] + [{"date": today.isoformat(), "text": _text(text, NOTE_MAX)}])


def without(projects: list, pid: str) -> list:
    return [p for p in projects if p["id"] != pid]


def by_status(projects: list) -> dict:
    return {s: sorted((p for p in projects if p["status"] == s), key=lambda p: p["updated"], reverse=True)
            for s in STATUSES}


# ------------------------------------------------------------- assessments
def _entries(log: dict):
    for e in log.get("entries") or []:
        for slot in e.get("lessons") or []:
            yield e, slot


def assessments(log: dict, prefs: dict, name=lambda t: t) -> list:
    """Every assessment she has taken, newest first: [{"kind": quiz | unit |
    placement | capstone, "topic", "title", "score" (0–100 or None),
    "passed", "date", "attempts"}]."""
    from coach import quiz
    out = []
    for e, slot in _entries(log):
        q = slot.get("quiz") or {}
        if q.get("attempts") or q.get("best") is not None:
            best = q.get("best") if q.get("best") is not None else q.get("score")
            out.append({"kind": "quiz", "topic": e.get("topic", ""), "title": slot.get("title") or f"Lesson {slot.get('n')}",
                        "n": slot.get("n"), "score": best, "passed": quiz.passed(best) or bool(slot.get("completed")),
                        "date": slot.get("passed_on") or e.get("date", ""), "attempts": q.get("attempts") or 1})
        uc = slot.get("unit_check")
        if isinstance(uc, dict) and uc.get("attempts"):
            out.append({"kind": "unit", "topic": e.get("topic", ""), "title": slot.get("unit") or "Unit check",
                        "n": slot.get("n"), "score": uc.get("best"), "passed": bool(uc.get("passed_on")),
                        "date": uc.get("passed_on") or uc.get("last_on") or e.get("date", ""),
                        "attempts": uc.get("attempts")})
    for topic, d in (prefs.get("diag") or {}).items():
        if d.get("done"):
            asked = d.get("asked") or []
            right = sum(1 for a in asked if a.get("right"))
            out.append({"kind": "placement", "topic": topic, "title": "Where to start",
                        "score": round(100 * right / len(asked)) if asked else None, "passed": True,
                        "date": d.get("date", ""), "attempts": 1})
    for key, c in (prefs.get("capstones") or {}).items():
        fb = c.get("feedback")
        if fb:
            from coach import capstone
            s = capstone.score(fb)
            out.append({"kind": "capstone", "topic": key.split(":")[0], "title": c["brief"].get("title") or "Capstone",
                        "score": round(100 * s), "passed": s >= CAPSTONE_PASS, "date": _day(c.get("at")),
                        "attempts": max(1, c.get("tries") or 1), "key": key})
    out.sort(key=lambda a: (a["date"] or "", a["kind"]), reverse=True)
    return out


def assessment_summary(rows: list) -> dict:
    """How she does: counts by kind, the share passed, the average score."""
    scored = [r["score"] for r in rows if isinstance(r.get("score"), (int, float))]
    kinds = {}
    for r in rows:
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    return {"count": len(rows), "passed": sum(1 for r in rows if r["passed"]),
            "average": round(sum(scored) / len(scored)) if scored else None, "kinds": kinds}


# ------------------------------------------------------------ certificates
def certificates(log: dict, prefs: dict, topics, name=lambda t: t) -> list:
    """What she has earned, newest first: a unit whose check she passed, a
    course whose every lesson she passed, a capstone that met its rubric.
    [{"id", "kind": unit | course | capstone, "topic", "title", "date"}].
    Derived each time: nothing is stored, so it always agrees with her record."""
    from coach import course, curriculum
    out = []
    for e, slot in _entries(log):
        uc = slot.get("unit_check")
        if isinstance(uc, dict) and uc.get("passed_on"):
            t = e.get("topic", "")
            out.append({"id": f"unit:{t}:{slot.get('n')}", "kind": "unit", "topic": t,
                        "title": slot.get("unit") or "Unit", "date": uc["passed_on"], "score": uc.get("best")})
    for t in topics:
        if not curriculum.has_syllabus(t):
            continue
        m = course.build(log, t)
        units = m["units"]
        whole = m["total"] == m["written"]
        if units and whole and all(u["state"] == "done" for u in units):
            days = [s.get("passed_on") or e.get("date", "") for e, s in _entries(log)
                    if e.get("topic") == t and (s.get("completed") or s.get("passed_on"))]
            out.append({"id": f"course:{t}", "kind": "course", "topic": t, "title": name(t),
                        "date": max(days) if days else "", "score": None})
    for key, c in (prefs.get("capstones") or {}).items():
        fb = c.get("feedback")
        if fb:
            from coach import capstone
            s = capstone.score(fb)
            if s >= CAPSTONE_PASS:
                out.append({"id": f"capstone:{key}", "kind": "capstone", "topic": key.split(":")[0],
                            "title": c["brief"].get("title") or "Capstone", "date": _day(c.get("at")),
                            "score": round(100 * s)})
    seen, kept = set(), []
    for c in sorted(out, key=lambda c: c["date"] or "", reverse=True):
        if c["id"] not in seen:
            seen.add(c["id"])
            kept.append(c)
    return kept


# --------------------------------------------------------------- portfolio
def portfolio(prefs: dict) -> list:
    """The work she shows: the projects she published, and every capstone she
    handed in. [{"kind": project | capstone, "id", "title", "summary", "date",
    "topics", "status"}], newest first."""
    out = []
    for p in parse_projects(prefs.get("projects")):
        if p["published"]:
            out.append({"kind": "project", "id": p["id"], "title": p["title"],
                        "summary": p["summary"] or p["question"], "date": p["updated"], "topics": p["topics"],
                        "status": p["status"], "notes": len(p["notes"])})
    for key, c in (prefs.get("capstones") or {}).items():
        if c.get("work"):
            out.append({"kind": "capstone", "id": key, "title": c["brief"].get("title") or "Capstone",
                        "summary": c["work"][:400], "date": _day(c.get("at")), "topics": [key.split(":")[0]],
                        "status": "done" if c.get("feedback") else "active", "notes": 0})
    out.sort(key=lambda w: w["date"] or "", reverse=True)
    return out
