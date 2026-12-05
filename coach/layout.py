"""The page compositions GNOSIS is built from (docs/design/REDESIGN_2026-12.md).

Every page names its composition once (page(kind)); the stylesheet
(coach/design.py) gives it its measure and its rhythm. The pieces here are
plain HTML for st.html: a masthead, the editorial section mark, oversized
numbers, a metadata line, a vertical flow (a path's stages), bar rows and a
heat strip (data). Controls stay Streamlit's own, placed around these.

Kinds:
  editorial  Home, Discover, a subject: a wide measure, an oversized statement
  grid       collections (subjects, certificates, portfolio): uneven tiles
  workspace  the plan, research, practice: an index beside the working column
  reading    a lesson, the reading plan: a narrow measure, larger type
  flow       a learning path, the setup: a vertical line of stages
  data       the record, assessments, the profile: numbers first
"""
from html import escape

import streamlit as st

KINDS = ("editorial", "grid", "workspace", "reading", "flow", "data")


def _e(v) -> str:
    return escape(str(v if v is not None else ""), quote=True)


def page(kind: str) -> None:
    """Name this page's composition (one per page)."""
    assert kind in KINDS, kind
    st.html(f'<div class="pg-kind" data-kind="{kind}" hidden></div>')


def masthead_html(title: str, kicker: str = "", meta: str = "", size: str = "l", lede: str = "") -> str:
    """The top of a page: small capitals, the title (size "xl": oversized,
    for an editorial page), one line of metadata, and an optional lede."""
    return (f'<header class="mh" data-size="{_e(size)}">'
            + (f'<p class="mh-k">{_e(kicker)}</p>' if kicker else "")
            + f'<h1 class="mh-t">{_e(title)}</h1>'
            + (f'<p class="mh-l">{_e(lede)}</p>' if lede else "")
            + (f'<p class="mh-m">{_e(meta)}</p>' if meta else "")
            + "</header>")


def masthead(title: str, kicker: str = "", meta: str = "", size: str = "l", lede: str = "") -> None:
    st.html(masthead_html(title, kicker, meta, size, lede))


def mark_html(label: str, number: int = None, aside: str = "") -> str:
    """An editorial section mark: a hairline, its number and its name, and
    a quiet note at the right."""
    n = f'<span class="sx-n">{number:02d}</span>' if number is not None else ""
    return (f'<div class="sx">{n}<span class="sx-l">{_e(label)}</span>'
            + (f'<span class="sx-a">{_e(aside)}</span>' if aside else "") + "</div>")


def mark(label: str, number: int = None, aside: str = "") -> None:
    st.html(mark_html(label, number, aside))


def meta_html(*parts) -> str:
    """Secondary facts as one compact line, separated by thin dots."""
    kept = [p for p in parts if p not in (None, "")]
    return '<p class="meta">' + '<i aria-hidden="true">·</i>'.join(f"<span>{_e(p)}</span>" for p in kept) + "</p>"


def figures_html(items, lead: bool = False) -> str:
    """Oversized numbers: [(value, label) or (value, unit, label)]. With
    lead, the first is the largest (the one number that matters most)."""
    cells = []
    for i, it in enumerate(items):
        value, unit, label = (it[0], "", it[1]) if len(it) == 2 else it
        cells.append(f'<div class="fg{" fg-lead" if lead and i == 0 else ""}">'
                     f'<span class="fg-v">{_e(value)}<small>{_e(unit)}</small></span>'
                     f'<span class="fg-l">{_e(label)}</span></div>')
    return f'<div class="fgs" data-n="{len(cells)}">' + "".join(cells) + "</div>"


def figures(items, lead: bool = False) -> None:
    st.html(figures_html(items, lead))


def flow_html(stages) -> str:
    """A vertical path: [{title, meta, state: done|here|next|later, n}]. The
    line is solid through what is done, a marker where she is."""
    out = []
    for i, s in enumerate(stages):
        state = s.get("state", "later")
        n = s.get("n", i + 1)
        out.append(f'<li class="fl" data-state="{_e(state)}"><span class="fl-n">{_e(n)}</span>'
                   f'<div class="fl-b"><p class="fl-t">{_e(s.get("title", ""))}</p>'
                   + (f'<p class="fl-m">{_e(s["meta"])}</p>' if s.get("meta") else "") + "</div></li>")
    return '<ol class="flow">' + "".join(out) + "</ol>"


def bars_html(rows, unit: str = "%") -> str:
    """Bar rows: [(label, value 0–100, note)]: a hairline track, a solid fill."""
    out = []
    for label, value, note in rows:
        v = max(0, min(100, int(round(value or 0))))
        out.append(f'<div class="br"><span class="br-l">{_e(label)}</span>'
                   f'<span class="br-t" role="img" aria-label="{_e(label)}: {v}{_e(unit)}"><i style="width:{v}%"></i></span>'
                   f'<span class="br-v">{_e(note)}</span></div>')
    return '<div class="brs">' + "".join(out) + "</div>"


def heat_html(cells, label: str = "") -> str:
    """A strip of days: [(iso date, level 0–3)], oldest first, in weeks of
    seven (columns), like a quiet ledger of the year."""
    out = []
    for iso, level in cells:
        out.append(f'<i data-l="{int(level)}" title="{_e(iso)}"></i>')
    return (f'<div class="heat" role="img" aria-label="{_e(label)}">' + "".join(out) + "</div>")
