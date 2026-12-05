"""The design system's compositions (coach/layout.py) and the bar's three
areas, as one stylesheet block added after style.py's own rules (so where
they meet, these win). Black and white; dark first. No "<" anywhere in it
(the sanitizer would drop the whole stylesheet)."""

SYSTEM = """
/* ================= DESIGN SYSTEM (docs/design/REDESIGN_2026-12.md) ================= */
:root {
  --fs-display: clamp(2.75rem, 6.4vw, 5.75rem);
  --fs-title: clamp(2.125rem, 3.6vw, 3.25rem);
  --fs-lede: clamp(1.0625rem, 1.4vw, 1.25rem);
  --fs-meta: 0.8125rem;
  --measure-wide: 1180px; --measure: 960px; --measure-read: 700px;
  --hair: light-dark(#E2E2E2, #242424);
}
.stApp p, .stApp li { font-size: 1rem; }

/* ---- the page's measure, by its composition ---- */
.stMainBlockContainer { max-width: var(--measure); }
:root:has(.pg-kind:is([data-kind="editorial"], [data-kind="grid"], [data-kind="data"], [data-kind="workspace"])) .stMainBlockContainer {
  max-width: var(--measure-wide) !important; padding-left: clamp(16px, 4vw, 56px); padding-right: clamp(16px, 4vw, 56px);
}
:root:has(.pg-kind[data-kind="reading"]) .stMainBlockContainer { max-width: var(--measure-read) !important; }
:root:has(.pg-kind[data-kind="reading"]) .stMainBlockContainer :is(p, li):not(.st-key-topnav *, [data-testid="stPopoverBody"] *) { font-size: 1.0625rem; line-height: 1.72; }
:root:has(.pg-kind[data-kind="flow"]) .stMainBlockContainer { max-width: 880px !important; }
/* a workspace: each section's name in a wide margin, its working column beside it */
@media (min-width: 900px) {
  :root:has(.pg-kind[data-kind="workspace"]) [class*="st-key-set_sec_"] { grid-template-columns: 15rem minmax(0, 46rem) !important; column-gap: clamp(32px, 5vw, 80px) !important; }
}
/* an editorial page: sections run full width (no margin column) */
:root:has(.pg-kind[data-kind="editorial"]) [class*="st-key-set_sec_"] { display: flex !important; flex-direction: column; }
[data-testid="stElementContainer"]:has(> .stHtml > .pg-kind),
[data-testid="stElementContainer"]:has(.pg-kind), [data-testid="stElementContainer"]:has(#nav-area) { display: none; }

/* ---- masthead ---- */
.mh { margin: 0 0 var(--space-2); }
.mh-k { margin: 0 0 var(--space-3) !important; font-size: 0.75rem !important; font-weight: 500; letter-spacing: 0.16em;
  text-transform: uppercase; color: var(--label-3); }
.stApp .mh-t { margin: 0; padding: 0; font-family: "Newsreader", "Noto Serif TC", serif; font-weight: 300;
  font-size: var(--fs-title); line-height: 1.04; letter-spacing: -0.015em; color: var(--label); }
.mh[data-size="xl"] .mh-t { font-size: var(--fs-display); line-height: 0.98; letter-spacing: -0.025em; max-width: 14ch; }
.mh[data-size="m"] .mh-t { font-size: clamp(1.75rem, 2.6vw, 2.25rem); }
.mh-l { margin: var(--space-4) 0 0 !important; max-width: 38rem; font-size: var(--fs-lede) !important; line-height: 1.5;
  color: var(--label-2); }
.mh-m, .meta { margin: var(--space-3) 0 0 !important; font-size: var(--fs-meta) !important; line-height: 1.5; color: var(--label-3);
  display: flex; flex-wrap: wrap; column-gap: 8px; row-gap: 2px; font-variant-numeric: tabular-nums; }
.meta i { font-style: normal; opacity: 0.6; }
.meta span { white-space: nowrap; }

/* ---- the editorial section mark: hairline, number, name ---- */
.sx { display: flex; align-items: baseline; gap: var(--space-3); margin: var(--space-6) 0 0; padding-top: var(--space-3);
  border-top: 1px solid var(--hair); }
.sx-n { font-family: "Newsreader", serif; font-size: 0.9375rem; color: var(--label-3); font-variant-numeric: lining-nums tabular-nums; }
.sx-l { font-size: 0.75rem; font-weight: 500; letter-spacing: 0.14em; text-transform: uppercase; color: var(--label); }
.sx-a { margin-left: auto; font-size: var(--fs-meta); color: var(--label-3); }

/* ---- oversized numbers ---- */
.fgs { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 0; border-top: 1px solid var(--hair); }
.fg { padding: var(--space-4) var(--space-4) var(--space-4) 0; display: flex; flex-direction: column; gap: 4px; min-width: 0; }
.fg + .fg { padding-left: var(--space-4); border-left: 1px solid var(--hair); }
.fg-v { font-family: "Newsreader", "Noto Serif TC", serif; font-weight: 300; font-size: clamp(2.25rem, 3.6vw, 3.25rem);
  line-height: 1; color: var(--label); font-variant-numeric: lining-nums tabular-nums; }
.fg-v small { margin-left: 4px; font-family: Inter, sans-serif; font-size: 0.8125rem; color: var(--label-3); }
.fg-l { font-size: var(--fs-meta); color: var(--label-3); }
.fgs:has(.fg-lead) { display: flex; flex-wrap: wrap; align-items: stretch; }
.fgs:has(.fg-lead) .fg { flex: 1 1 96px; justify-content: flex-end; }
.fgs:has(.fg-lead) .fg-lead { flex: 2.2 1 240px; }
.fg-lead .fg-v { font-size: clamp(4rem, 8vw, 7.5rem); letter-spacing: -0.03em; }
.fgs:has(.fg-lead) .fg:not(.fg-lead) .fg-v { font-size: clamp(1.625rem, 2.3vw, 2.25rem); white-space: nowrap; }
@media (max-width: 640px) {
  .fgs { grid-template-columns: 1fr 1fr; }
  .fgs:has(.fg-lead) .fg { flex: 1 1 40%; }
  .fgs:has(.fg-lead) .fg-lead { flex: 1 1 100%; }
  .fg { padding: var(--space-3) var(--space-3) var(--space-3) 0; border-top: 1px solid var(--hair); }
  .fg + .fg { padding-left: 0; border-left: none; }
  .fg:nth-child(even) { padding-left: var(--space-3); border-left: 1px solid var(--hair); }
  .fg-lead { grid-column: 1 / -1; border-left: none !important; padding-left: 0 !important; }
  .fgs:has(.fg-lead) .fg:not(.fg-lead):nth-child(odd) { padding-left: var(--space-3); border-left: 1px solid var(--hair); }
  .fgs:has(.fg-lead) .fg:not(.fg-lead):nth-child(even) { padding-left: 0; border-left: none; }
  .fg-lead .fg-v { font-size: 4.5rem; }
}

/* ---- a vertical flow (a path's stages) ---- */
.flow { list-style: none; margin: 0; padding: 0; position: relative; }
.fl { position: relative; display: grid; grid-template-columns: 44px minmax(0, 1fr); column-gap: var(--space-4); padding: 0 0 var(--space-5); margin: 0; }
.fl::before { content: ""; position: absolute; left: 21px; top: 30px; bottom: 0; width: 1px; background: var(--hair); }
.fl:last-child::before { display: none; }
.fl[data-state="done"]::before { background: var(--label-3); }
.fl-n { width: 44px; height: 30px; display: grid; place-items: center; font-family: "Newsreader", serif; font-size: 0.9375rem;
  color: var(--label-3); font-variant-numeric: lining-nums tabular-nums; }
.fl[data-state="done"] .fl-n { color: var(--label-2); }
.fl[data-state="here"] .fl-n { color: var(--env); background: var(--strong); width: 30px; margin-left: 7px; border-radius: 50%; font-weight: 400; }
.fl-t { margin: 3px 0 0 !important; font-size: 1rem !important; color: var(--label-2); }
.fl[data-state="here"] .fl-t, .fl[data-state="done"] .fl-t { color: var(--label); }
.fl[data-state="here"] .fl-t { font-weight: 500; }
.fl-m { margin: 2px 0 0 !important; font-size: var(--fs-meta) !important; color: var(--label-3); }

/* ---- bar rows ---- */
.brs { display: flex; flex-direction: column; }
.br { display: grid; grid-template-columns: minmax(0, 14rem) minmax(0, 1fr) 7rem; align-items: center; column-gap: var(--space-4);
  padding: 10px 0; border-bottom: 1px solid var(--hair); }
.br-l { font-size: 0.9375rem; color: var(--label); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.br-t { position: relative; height: 2px; background: var(--hair); }
.br-t i { position: absolute; left: 0; top: -1px; height: 4px; background: var(--label); }
.br-v { font-size: var(--fs-meta); color: var(--label-3); text-align: right; font-variant-numeric: tabular-nums; }
@media (max-width: 640px) {
  .br { grid-template-columns: minmax(0, 1fr) auto; row-gap: 8px; }
  .br-t { grid-column: 1 / -1; grid-row: 2; }
}

/* ---- a heat strip of days (weeks as columns) ---- */
.heat { display: grid; grid-auto-flow: column; grid-template-rows: repeat(7, 10px); grid-auto-columns: 10px; gap: 3px;
  overflow-x: auto; padding-bottom: 4px; }
.heat i { display: block; width: 10px; height: 10px; border-radius: 2px; background: var(--surface-2); }
.heat i[data-l="1"] { background: light-dark(#BDBDBD, #4A4A4A); }
.heat i[data-l="2"] { background: light-dark(#6E6E6E, #9A9A9A); }
.heat i[data-l="3"] { background: var(--label); }

/* ---- an asymmetric collection: uneven tiles on hairlines, no boxes ---- */
.tiles { display: grid; grid-template-columns: repeat(12, minmax(0, 1fr)); column-gap: clamp(24px, 3vw, 48px); }
.tile { grid-column: span 4; position: relative; padding: var(--space-4) 0 var(--space-6); min-height: 180px;
  border-top: 1px solid var(--hair); display: flex; flex-direction: column; gap: var(--space-2); }
.tile[data-w="wide"] { border-top-color: var(--label); }
.tile[data-w="wide"] { grid-column: span 8; }
.tile[data-w="half"] { grid-column: span 6; }
.tile-k { margin: 0 !important; font-size: 0.75rem !important; letter-spacing: 0.14em; text-transform: uppercase; color: var(--label-3); }
.tile-t { margin: 0 !important; font-family: "Newsreader", "Noto Serif TC", serif; font-weight: 300; font-size: 1.75rem !important;
  line-height: 1.1; color: var(--label); }
.tile[data-w="wide"] .tile-t { font-size: clamp(2rem, 3.4vw, 2.75rem) !important; }
.tile-d { margin: 0 !important; font-size: 0.9375rem !important; line-height: 1.5; color: var(--label-2); max-width: 34rem; }
.tile .meta { margin-top: auto !important; }
@media (max-width: 900px) {
  .tile, .tile[data-w="wide"], .tile[data-w="half"] { grid-column: span 6; }
}
@media (max-width: 640px) {
  .tiles { grid-template-columns: minmax(0, 1fr); }
  .tile, .tile[data-w="wide"], .tile[data-w="half"] { grid-column: 1 / -1; min-height: 0; }
}

/* ---- the bar: Today, then the three areas ---- */
.st-key-nav_discover, .st-key-nav_learning, .st-key-nav_research { display: flex; align-items: center; }
:is(.st-key-nav_discover, .st-key-nav_learning, .st-key-nav_research) button {
  position: relative; height: 56px; min-height: 56px; padding: 0 16px !important; border-radius: 0; border: none !important;
  background: transparent !important; box-shadow: none !important; color: var(--label-2); touch-action: manipulation;
}
:is(.st-key-nav_discover, .st-key-nav_learning, .st-key-nav_research) button p { font-size: 0.875rem; font-weight: 500; color: inherit; white-space: nowrap; }
:is(.st-key-nav_discover, .st-key-nav_learning, .st-key-nav_research) button [data-testid="stIconMaterial"] { font-size: 16px; opacity: 0.6; }
@media (hover: hover) { :is(.st-key-nav_discover, .st-key-nav_learning, .st-key-nav_research) button:hover { color: var(--label); } }
:is(.st-key-nav_discover, .st-key-nav_learning, .st-key-nav_research) button:focus-visible { outline: 1px solid var(--outline) !important; outline-offset: -8px; }
/* the area of the page she is on: full ink, a line on the bar's edge (like Today's) */
:root:has(#nav-area[data-area="discover"]) .st-key-nav_discover button,
:root:has(#nav-area[data-area="learning"]) .st-key-nav_learning button,
:root:has(#nav-area[data-area="research"]) .st-key-nav_research button { color: var(--label); }
:root:has(#nav-area[data-area="discover"]) .st-key-nav_discover button::after,
:root:has(#nav-area[data-area="learning"]) .st-key-nav_learning button::after,
:root:has(#nav-area[data-area="research"]) .st-key-nav_research button::after {
  content: ""; position: absolute; left: 16px; right: 16px; bottom: 0; height: 2px; background: var(--label);
}
.st-key-nav_learning button[data-due]::before {
  content: ""; position: absolute; top: 16px; right: 8px; width: 5px; height: 5px; border-radius: 50%; background: var(--label);
}
/* each panel: the area's name, its pages, a line of metadata under each */
:is(.st-key-nav_discover_list, .st-key-nav_learning_list, .st-key-nav_research_list) { min-width: 248px; max-height: calc(100dvh - 96px);
  overflow-y: auto; overscroll-behavior: contain; padding: 0 4px 4px; }
:is(.st-key-nav_discover_list, .st-key-nav_learning_list, .st-key-nav_research_list) [data-testid="stPageLink-NavLink"] { padding: 8px 8px 2px; min-height: 0; }
:is(.st-key-nav_discover_list, .st-key-nav_learning_list, .st-key-nav_research_list) [data-testid="stPageLink-NavLink"] p { font-size: 0.9375rem; color: var(--label); }
.st-key-nav_search_panel { display: none; }
@media (max-width: 400px) { .st-key-nav_search_panel { display: block; } }
.st-key-nav_search_panel button { min-height: 36px; padding: 0 8px !important; color: var(--label) !important; }
.mn-meta { margin: -2px 0 0 !important; padding: 0 8px 8px; font-size: 0.75rem !important; color: var(--label-3); }
@media (max-width: 640px) {
  :is(.st-key-nav_discover, .st-key-nav_learning, .st-key-nav_research) button { padding: 0 8px !important; }
  :is(.st-key-nav_discover, .st-key-nav_learning, .st-key-nav_research) button p { font-size: 0.8125rem; }
  :is(.st-key-nav_discover, .st-key-nav_learning, .st-key-nav_research) button [data-testid="stIconMaterial"] { display: none; }
  :root:has(#nav-area[data-area]) :is(.st-key-nav_discover, .st-key-nav_learning, .st-key-nav_research) button::after { left: 8px; right: 8px; }
  .st-key-topnav [data-testid="stPageLink-NavLink"] { padding: 0 8px !important; }
  /* the panels' arrows give way on a phone, so the whole bar fits */
  :is(.st-key-nav_discover, .st-key-nav_learning, .st-key-nav_research) button svg,
  :is(.st-key-nav_discover, .st-key-nav_learning, .st-key-nav_research) button > div > :not(:first-child) { display: none !important; }
  [data-testid="stLayoutWrapper"]:has(> .st-key-topnav) { left: calc(var(--cx-main, 50%) - 29px) !important; }
}
@media (max-width: 400px) {
  :is(.st-key-nav_discover, .st-key-nav_learning, .st-key-nav_research) button { padding: 0 5px !important; }
  :is(.st-key-nav_discover, .st-key-nav_learning, .st-key-nav_research) button p,
  .st-key-topnav [data-testid="stPageLink-NavLink"] p { font-size: 0.78rem !important; }
  .st-key-topnav [data-testid="stPageLink-NavLink"] { padding: 0 5px !important; }
  .st-key-nav_search { display: none !important; }      /* Search is first in Discover's panel */
  .st-key-account_menu button { margin-left: 4px !important; }
}
/* ---- research log, assessment rows ---- */
.rs-log { list-style: none; margin: 0; padding: 0; }
.rs-log li { display: grid; grid-template-columns: 6.5rem minmax(0, 1fr); column-gap: var(--space-4); padding: 12px 0;
  border-top: 1px solid var(--hair); margin: 0; }
.rs-log .rs-d { font-size: var(--fs-meta); color: var(--label-3); font-variant-numeric: tabular-nums; padding-top: 3px; }
.rs-log p { margin: 0 !important; white-space: pre-wrap; }
@media (max-width: 640px) { .rs-log li { grid-template-columns: minmax(0, 1fr); row-gap: 2px; } }
.st-key-rs_index .stButton button[kind="tertiary"] { justify-content: flex-start; text-align: left; min-height: 40px; color: var(--label-2); }
.st-key-rs_index .stButton button[kind="tertiary"]:has([data-testid="stIconMaterial"]) { color: var(--label); font-weight: 500; }
.as-list { border-top: 1px solid var(--hair); }
.as-row { display: grid; grid-template-columns: 4.5rem minmax(0, 1fr) auto; grid-template-areas: "s t d" "s m d";
  column-gap: var(--space-4); padding: 12px 0; border-bottom: 1px solid var(--hair); align-items: baseline; }
.as-s { grid-area: s; font-family: "Newsreader", serif; font-size: 1.625rem; font-weight: 300; line-height: 1; color: var(--label);
  font-variant-numeric: lining-nums tabular-nums; }
.as-row[data-passed="false"] .as-s { color: var(--label-3); }
.as-t { grid-area: t; font-size: 0.9375rem; color: var(--label); }
.as-m { grid-area: m; font-size: var(--fs-meta); color: var(--label-3); }
.as-d { grid-area: d; font-size: var(--fs-meta); color: var(--label-3); white-space: nowrap; }
/* a certificate: a plate with a rule of ink on top */
.cert .tile-t { font-size: 2rem !important; }

/* ---- the topics index: lesson span, then the topic, in columns ---- */
.tp-list { list-style: none; margin: var(--space-3) 0 0; padding: 0; columns: 3 18rem; column-gap: clamp(24px, 3vw, 48px); }
.tp-list li { break-inside: avoid; display: grid; grid-template-columns: 4.25rem minmax(0, 1fr); column-gap: var(--space-3);
  padding: 7px 0; margin: 0; border-bottom: 1px solid var(--hair); }
.tp-n { font-size: 0.75rem; color: var(--label-3); font-variant-numeric: tabular-nums; padding-top: 3px; }
.tp-t { font-size: 0.9375rem; color: var(--label); }

/* ---- Home: the subject is the statement; the day's progress stands beside it ---- */
.st-key-course_card :is(.lq-label, .lq-title, .lq-topic) { display: none; }
.st-key-course_card .lq-head { justify-content: flex-start; }
.st-key-course_card .lq-pct { font-size: clamp(4.5rem, 9vw, 8rem) !important; line-height: 0.9; letter-spacing: -0.04em; font-weight: 300; }
.st-key-course_card .lq-pct .unit { font-size: 0.32em; letter-spacing: 0; }
.st-key-course_card { padding-bottom: var(--space-2); }
/* under the opening, Home reads as one column aligned with the statement */
:root:has(.st-key-course_card) .stMainBlockContainer > [data-testid="stVerticalBlock"] > :not([data-testid="stLayoutWrapper"]:has(> [data-testid="stHorizontalBlock"] .st-key-course_card)):not(:has(.st-key-topnav)):not(:has(.st-key-chat_dock)) {
  max-width: 760px;
}
:root:has(.st-key-course_card) [data-testid="stHorizontalBlock"]:has(.st-key-course_card) {
  padding-bottom: var(--space-5); border-bottom: 1px solid var(--hair); margin-bottom: var(--space-3);
}
.st-key-today_turns, .st-key-today_links { margin-top: var(--space-2); }
.today-turns { font-size: var(--fs-meta) !important; color: var(--label-3); }
@media (max-width: 640px) {
  .st-key-course_card .lq-pct { font-size: 4rem !important; }
}

/* ---- Discover: each subject an exhibit (its object, its name, its line) ---- */
.dc { display: flex; flex-direction: column; gap: var(--space-4); padding-top: var(--space-4); border-top: 1px solid var(--hair); }
.dc-art { width: 100%; aspect-ratio: 4 / 3; background-color: var(--surface); background-size: cover; background-position: center;
  background-repeat: no-repeat; filter: grayscale(1) contrast(1.05); }
:root[data-scheme="dark"] .dc-art:not(.is-themed) { filter: grayscale(1) contrast(1.05) brightness(0.86); }
.dc-art.is-cut { background-size: contain !important; background-color: transparent; }
.dc-art.no-art { display: grid; place-items: center; }
.dc-art.no-art::after { content: attr(data-initial); font-family: "Newsreader", serif; font-weight: 300; font-size: 5rem; color: var(--label-3); }
.dc-body { display: flex; flex-direction: column; gap: 6px; }
.dc-t { margin: 0 !important; font-family: "Newsreader", "Noto Serif TC", serif; font-weight: 300; font-size: 1.75rem !important; line-height: 1.1; color: var(--label); }
.dc-next { margin: 4px 0 0 !important; font-size: 0.875rem !important; color: var(--label-2); }
.dc-feature { display: grid; grid-template-columns: minmax(0, 7fr) minmax(0, 5fr); column-gap: clamp(24px, 4vw, 64px); align-items: end; border-top: none; padding-top: var(--space-2); }
.dc-feature .dc-art { aspect-ratio: 16 / 10; }
.dc-feature .dc-t { font-size: clamp(2.5rem, 4.6vw, 4rem) !important; line-height: 1; }
@media (max-width: 640px) { .dc-feature { grid-template-columns: minmax(0, 1fr); row-gap: var(--space-4); } }
[class*="st-key-sc_acts_"] { column-gap: var(--space-5) !important; margin-top: var(--space-2); }
.tp-list, .flow, .rs-log { margin-left: 0 !important; padding-left: 0 !important; }

/* ---- the entrance: the house's name beside the way in ---- */
:root:has(.si-hall) .stMainBlockContainer { max-width: var(--measure-wide) !important; padding-left: clamp(16px, 4vw, 56px); padding-right: clamp(16px, 4vw, 56px); }
:root:has(.si-hall) .st-key-signin { margin: 0 0 0 auto; max-width: 24rem; }
:root:has(.si-hall) .st-key-signin .si-title { display: none; }
.si-hall { padding: clamp(24px, 10vh, 140px) 0 var(--space-6); }
.stApp .si-brand { margin: 0; padding: 0; font-family: "Newsreader", serif; font-weight: 300; font-size: clamp(4rem, 11vw, 10rem);
  line-height: 0.88; letter-spacing: -0.04em; color: var(--label); }
.si-hall-lede { margin: var(--space-5) 0 0 !important; max-width: 30rem; font-size: var(--fs-lede) !important; line-height: 1.5; color: var(--label-2); }
.si-rooms { list-style: none; margin: var(--space-7) 0 0 !important; padding: 0 !important; display: grid; grid-template-columns: repeat(2, minmax(0, 14rem)); column-gap: var(--space-6); }
.si-rooms li { margin: 0; padding: 8px 0; border-top: 1px solid var(--hair); font-size: 0.875rem; color: var(--label-2); display: flex; gap: var(--space-3); }
.si-rooms li span { color: var(--label-3); font-variant-numeric: tabular-nums; }
@media (max-width: 900px) {
  :root:has(.si-hall) .st-key-signin { margin: 0 auto; }
  .si-hall { padding: var(--space-6) 0 0; }
  .si-rooms { display: none; }
  .stApp .si-brand { font-size: clamp(3.5rem, 18vw, 6rem); }
}

/* no sidebar: its toggle has nothing to open (a personal app's key box aside) */
:root:not(:has([data-testid="stSidebarUserContent"] [data-testid="stExpander"])) [data-testid="stExpandSidebarButton"] { display: none; }
"""

# ---------------------------------------------------------------------------
# MOTION: "a private museum after dark" (docs/design/REDESIGN_2026-12.md §6).
# One timing system, four scales; content is never held back: everything is
# readable within a fraction of a second, the slower parts are light and
# position settling around it. Only opacity, transform, clip-path and
# mask-position move (cheap to draw); nothing keeps a transform after it
# lands (a kept transform would trap the fixed chat box: style.py "arrive").
# ---------------------------------------------------------------------------
MOTION = """
:root {
  /* timing: a touch, a component, the content, a room */
  --m-micro: 160ms; --m-comp: 340ms; --m-content: 680ms; --m-room: 1050ms;
  /* weight: arrives quickly and settles slowly, like something heavy set down */
  --e-weight: cubic-bezier(0.16, 1, 0.3, 1);
  /* a door: sets off and arrives at the same deliberate pace */
  --e-door: cubic-bezier(0.76, 0, 0.24, 1);
  /* light: rises gently, never snaps */
  --e-light: cubic-bezier(0.4, 0, 0.2, 1);
}

/* the room's light: one faint warm pool from above, in the dark only (gallery lighting, not a glow) */
:root[data-scheme="dark"] .stApp {
  background: radial-gradient(1400px 620px at 50% -220px, rgba(255, 244, 228, 0.045), transparent 70%) no-repeat fixed, #000;
}

/* ---- every page: blocks settle in place (replaces the old rise) ---- */
.stMainBlockContainer > [data-testid="stVerticalBlock"] > :not(:has(> .st-key-topnav)) {
  animation: m-settle var(--m-content) var(--e-weight) backwards;
}
@keyframes m-settle { from { opacity: 0; transform: translateY(6px); } }
/* a step within the same area: quicker and quieter */
:root:has(#pg-move[data-move="step"]) .stMainBlockContainer > [data-testid="stVerticalBlock"] > :not(:has(> .st-key-topnav)) {
  animation: m-step var(--m-comp) var(--e-weight) backwards;
}
@keyframes m-step { from { opacity: 0; } }
/* another room: the content comes from the side she moved toward, the light rising as it comes */
:root:has(#pg-move[data-move="room"][data-way="fwd"]) .stMainBlockContainer > [data-testid="stVerticalBlock"] > :not(:has(> .st-key-topnav)) {
  animation: m-room-fwd var(--m-room) var(--e-weight) backwards;
}
:root:has(#pg-move[data-move="room"][data-way="back"]) .stMainBlockContainer > [data-testid="stVerticalBlock"] > :not(:has(> .st-key-topnav)) {
  animation: m-room-back var(--m-room) var(--e-weight) backwards;
}
@keyframes m-room-fwd { from { opacity: 0; transform: translateX(28px); } 40% { opacity: 1; } }
@keyframes m-room-back { from { opacity: 0; transform: translateX(-28px); } 40% { opacity: 1; } }
/* ...and in a few steps, so the room is read in order: its name first, then what is in it */
:root:has(#pg-move:is([data-move="room"], [data-move="first"])) .stMainBlockContainer > [data-testid="stVerticalBlock"] > :nth-child(n+4):not(:has(> .st-key-topnav)) { animation-delay: 90ms; }
:root:has(#pg-move:is([data-move="room"], [data-move="first"])) .stMainBlockContainer > [data-testid="stVerticalBlock"] > :nth-child(n+6):not(:has(> .st-key-topnav)) { animation-delay: 170ms; }
:root:has(#pg-move:is([data-move="room"], [data-move="first"])) .stMainBlockContainer > [data-testid="stVerticalBlock"] > :nth-child(n+8):not(:has(> .st-key-topnav)) { animation-delay: 240ms; }

/* ---- leaving a room: the content dims as the lights go down (motion.py marks the moment) ---- */
:root[data-cx-leaving] .stMainBlockContainer > [data-testid="stVerticalBlock"] > :not(:has(> .st-key-topnav)) {
  opacity: 0.18; transition: opacity 280ms var(--e-light);
}

/* ---- entering GNOSIS: the dark establishes itself, the light rises, the house's name, then the way around ---- */
.stApp::after {
  content: ""; position: fixed; inset: 0; z-index: 999991; pointer-events: none; opacity: 0;
  background: radial-gradient(900px 520px at 30% 22%, transparent 0%, var(--env) 78%);
}
:root:has(#pg-move[data-move="first"]) .stApp::after, :root:has(.si-hall) .stApp::after { animation: m-lights 1200ms var(--e-light) both; }
:root:has(#pg-move[data-move="room"]) .stApp::after { animation: m-lights 760ms var(--e-light) both; }
@keyframes m-lights { from { opacity: 0.92; } to { opacity: 0; } }
:root:has(#pg-move[data-move="first"]) [data-testid="stLayoutWrapper"]:has(> .st-key-topnav) {
  animation: m-nav var(--m-content) var(--e-weight) 380ms backwards;
}
@keyframes m-nav { from { opacity: 0; } }

/* ---- architectural reveal: a title rises out of its own edge, the small capitals lit first ---- */
.mh-t, .si-brand, .w-title, .dc-feature .dc-t {
  animation: m-unveil 1000ms var(--e-weight) backwards;
}
@keyframes m-unveil { from { clip-path: inset(0 0 100% 0); transform: translateY(0.18em); } to { clip-path: inset(0 0 -20% 0); transform: none; } }
.mh-k { animation: m-lit 700ms var(--e-light) backwards; }
.mh-l, .si-hall-lede { animation: m-lit 800ms var(--e-light) 240ms backwards; }
.mh-m, .si-rooms { animation: m-lit 800ms var(--e-light) 380ms backwards; }
@keyframes m-lit { from { opacity: 0; } }
/* the section mark: its rule drawn across, then its name */
.sx { border-top-color: transparent !important; background: linear-gradient(var(--hair), var(--hair)) no-repeat 0 0 / 100% 1px;
  animation: m-rule 900ms var(--e-door) backwards; }
@keyframes m-rule { from { background-size: 0 1px; } }

/* ---- curated presentation: an exhibit's object revealed first, its name and words after ---- */
.dc-art, .w-object, .sg-art:not(.no-art) { animation: m-expose 1300ms var(--e-weight) backwards; }
@keyframes m-expose { from { clip-path: inset(0 0 0 100%); opacity: 0.4; } to { clip-path: inset(0); opacity: 1; } }
.dc-body { animation: m-lit 700ms var(--e-light) 280ms backwards; }
.dc-feature .dc-art { animation-duration: 1500ms; }
[data-testid="stColumn"]:nth-child(2) .dc-art { animation-delay: 120ms; }
[data-testid="stColumn"]:nth-child(3) .dc-art { animation-delay: 240ms; }
[data-testid="stColumn"]:nth-child(2) .dc-body { animation-delay: 400ms; }
[data-testid="stColumn"]:nth-child(3) .dc-body { animation-delay: 520ms; }
/* an exhibit under the hand: its object comes up into the light a little (no lift, no scale) */
@media (hover: hover) {
  .dc-art { transition: filter var(--m-comp) var(--e-light); }
  [class*="st-key-sc_"]:hover .dc-art { filter: grayscale(1) contrast(1.08) brightness(1.06); }
  :root[data-scheme="dark"] [class*="st-key-sc_"]:hover .dc-art:not(.is-themed) { filter: grayscale(1) contrast(1.08) brightness(1); }
}

/* ---- the personal collection: numbers set down, bars drawn, the half-year exposed left to right ---- */
.fg-v { animation: m-unveil 900ms var(--e-weight) backwards; }
.fg:nth-child(2) .fg-v { animation-delay: 80ms; } .fg:nth-child(3) .fg-v { animation-delay: 140ms; }
.fg:nth-child(4) .fg-v { animation-delay: 200ms; } .fg:nth-child(n+5) .fg-v { animation-delay: 250ms; }
.fg-l { animation: m-lit 700ms var(--e-light) 300ms backwards; }
.br-t i { transform-origin: left; animation: m-draw 1100ms var(--e-weight) 200ms backwards; }
@keyframes m-draw { from { transform: scaleX(0); } }
.heat { -webkit-mask-image: linear-gradient(90deg, #000 45%, transparent 55%); mask-image: linear-gradient(90deg, #000 45%, transparent 55%);
  -webkit-mask-size: 260% 100%; mask-size: 260% 100%; -webkit-mask-position: 0 0; mask-position: 0 0; animation: m-sweep 1400ms var(--e-door) backwards; }
@keyframes m-sweep { from { -webkit-mask-position: 100% 0; mask-position: 100% 0; } }
/* a path: its line drawn down through what is done, stage by stage */
.fl { animation: m-lit 600ms var(--e-light) backwards; }
.fl:nth-child(2) { animation-delay: 80ms; } .fl:nth-child(3) { animation-delay: 160ms; } .fl:nth-child(4) { animation-delay: 240ms; }
.fl:nth-child(n+5) { animation-delay: 300ms; }
.fl::before { transform-origin: top; animation: m-drop 900ms var(--e-weight) 200ms backwards; }
@keyframes m-drop { from { transform: scaleY(0); } }
.tile { animation: m-lit 700ms var(--e-light) backwards; }
.tile:nth-child(2) { animation-delay: 90ms; } .tile:nth-child(3) { animation-delay: 170ms; } .tile:nth-child(n+4) { animation-delay: 240ms; }

/* ---- the reading room: the lesson stands still; only the whole settles, once, quietly ---- */
@media (prefers-reduced-motion: no-preference) {
:root:has(.pg-kind[data-kind="reading"]) .stMainBlockContainer > [data-testid="stVerticalBlock"] > :not(:has(> .st-key-topnav)),
:root:has(.st-key-course_card) .stMainBlockContainer > [data-testid="stVerticalBlock"] > :not(:has(> .st-key-topnav)):not(:has(.st-key-course_card)) {
  animation: m-step 520ms var(--e-light) backwards !important; animation-delay: 0ms !important;
}
}

/* ---- micro-interactions: precise, tactile, never bouncing ---- */
@media (prefers-reduced-motion: no-preference) {
.stButton button, .stFormSubmitButton button, .stDownloadButton button, [data-testid="stPopover"] button {
  transition: background-color var(--m-micro) var(--e-light), color var(--m-micro) var(--e-light),
              border-color var(--m-micro) var(--e-light), transform var(--m-micro) var(--e-weight) !important;
}
}
.stButton button:active:not(:disabled), .stFormSubmitButton button:active:not(:disabled) { transform: scale(0.985); }
/* a words-only action: its underline drawn in from the left under the pointer */
.stButton button[kind="tertiary"] p, [data-testid="stPageLink-NavLink"] p { background: linear-gradient(currentColor, currentColor) no-repeat 0 100% / 0 1px; transition: background-size var(--m-comp) var(--e-weight), color var(--m-micro) var(--e-light); }
@media (hover: hover) {
  .stMainBlockContainer .stButton button[kind="tertiary"]:hover p { background-size: 100% 1px; }
  :is(.st-key-nav_discover_list, .st-key-nav_learning_list, .st-key-nav_research_list) [data-testid="stPageLink-NavLink"]:hover p { background-size: 100% 1px; }
}
/* the area's mark on the bar grows from its centre */
:is(.st-key-nav_discover, .st-key-nav_learning, .st-key-nav_research) button::after { animation: m-mark var(--m-comp) var(--e-weight) backwards; }
@keyframes m-mark { from { transform: scaleX(0); } }
/* a panel opens like a drawer being drawn: from its top edge down */
[data-baseweb="popover"]:has(:is(.st-key-nav_discover_list, .st-key-nav_learning_list, .st-key-nav_research_list)) > div {
  animation: m-drawer var(--m-comp) var(--e-weight) backwards;
}
@keyframes m-drawer { from { opacity: 0; clip-path: inset(0 0 100% 0); } to { opacity: 1; clip-path: inset(0 0 -10% 0); } }
:is(.st-key-nav_discover_list, .st-key-nav_learning_list, .st-key-nav_research_list) > div { animation: m-lit var(--m-comp) var(--e-light) backwards; }
:is(.st-key-nav_discover_list, .st-key-nav_learning_list, .st-key-nav_research_list) > div:nth-child(n+3) { animation-delay: 60ms; }
:is(.st-key-nav_discover_list, .st-key-nav_learning_list, .st-key-nav_research_list) > div:nth-child(n+5) { animation-delay: 110ms; }
/* a dialog: the room behind it dims, it settles forward */
[role="dialog"] { animation: m-dialog var(--m-content) var(--e-weight) backwards; }
@keyframes m-dialog { from { opacity: 0; transform: translateY(10px) scale(0.985); } }
/* a disclosure: what it holds is lit as it opens */
details[open] > :not(summary) { animation: m-lit var(--m-comp) var(--e-light) backwards; }
details summary svg { transition: transform var(--m-comp) var(--e-weight); }
/* fields: the edge comes up to full ink on focus */
.stApp :is(input, textarea) { transition: box-shadow var(--m-comp) var(--e-light), background-color var(--m-comp) var(--e-light); }
/* a toast: in from the edge, weighted */
[data-testid="stToast"] { animation: m-toast var(--m-content) var(--e-weight) backwards; }
@keyframes m-toast { from { opacity: 0; transform: translateY(12px); } }

/* ---- still, for those who ask for it ---- */
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation: none !important; transition: none !important; }
  .stApp::after { display: none; }
}
"""
