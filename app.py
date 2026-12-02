"""YardFlow - Overview Dashboard (mock data only).

Run with:  streamlit run app.py
Structure: DATA -> CSS -> small HTML helpers -> section renderers -> main().
Each section is its own function so other modules can reuse or replace it later.
"""
from datetime import datetime

import streamlit as st

st.set_page_config(page_title="YardFlow · Overview", page_icon="🚛", layout="wide")

# ───────────────────────────── Mock data ─────────────────────────────
QUEUE = [
    {"vehicle": "TS09 AB 4821", "carrier": "BlueDart Logistics", "arrival": "09:12 AM", "position": "01", "status": "Waiting", "dwell": "42m"},
    {"vehicle": "KA03 MN 7712", "carrier": "VRL Logistics", "arrival": "09:24 AM", "position": "02", "status": "Documents", "dwell": "36m"},
    {"vehicle": "TS08 CD 1904", "carrier": "Delhivery", "arrival": "09:31 AM", "position": "03", "status": "Slot Assigned", "dwell": "29m"},
    {"vehicle": "AP28 EF 6032", "carrier": "TCI Express", "arrival": "09:45 AM", "position": "04", "status": "Loading", "dwell": "18m"},
    {"vehicle": "TS10 GH 8215", "carrier": "Safexpress", "arrival": "10:02 AM", "position": "05", "status": "Waiting", "dwell": "11m"},
]
PILL = {  # status -> (text colour, background)
    "Waiting": ("#8a5a00", "#f7e8c4"),
    "Documents": ("#3d5468", "#e1e9ef"),
    "Slot Assigned": ("#1f5a3c", "#dcebe1"),
    "Loading": ("#ffffff", "#1f4d36"),
}

# 12 visible slots: A row / B row separated by a drive lane. a=available, o=occupied, b=blocked
SLOTS = [
    ("A01", "o"), ("A02", "o"), ("A03", "a"), ("A04", "o"), ("A05", "a"), ("A06", "b"),
    ("B01", "o"), ("B02", "a"), ("B03", "o"), ("B04", "o"), ("B05", "a"), ("B06", "o"),
]
OCCUPIED, TOTAL = 24, 36

ACTIVITY = [
    ("10:12 AM", "TS08 CD 1904 assigned to Slot B04", "slot"),
    ("10:05 AM", "TS10 GH 8215 entered the yard", "enter"),
    ("09:58 AM", "TS09 AB 4821 added to queue", "queue"),
    ("09:42 AM", "KA03 MN 7712 documents validated", "doc"),
]
ALERTS = [
    {"vehicle": "TN09 BX 2210", "dwell": "4h 12m", "label": "Overdue · +1h 12m", "level": "red"},
    {"vehicle": "TS12 LM 9087", "dwell": "2h 48m", "label": "Approaching · 12m left", "level": "amber"},
    {"vehicle": "MH12 PQ 4476", "dwell": "2h 41m", "label": "Approaching · 19m left", "level": "amber"},
]

# ───────────────────────────── Icons ─────────────────────────────
def _svg(paths: str, size: int = 16) -> str:
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{paths}</svg>')

ICON = {
    "truck": _svg('<path d="M1 5h13v11H1zM14 9h4l4 4v3h-8z"/><circle cx="6" cy="18" r="2"/><circle cx="17" cy="18" r="2"/>'),
    "queue": _svg('<path d="M4 6h16M4 12h16M4 18h10"/>'),
    "grid": _svg('<rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/>'),
    "clock": _svg('<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>'),
    "alert": _svg('<path d="M12 3l10 18H2z"/><path d="M12 10v5M12 18v.5"/>'),
    "enter": _svg('<path d="M15 3h5v18h-5M10 17l5-5-5-5M15 12H3"/>', 14),
    "slot": _svg('<path d="M12 21s7-6 7-11a7 7 0 0 0-14 0c0 5 7 11 7 11z"/><circle cx="12" cy="10" r="2.5"/>', 14),
    "queue_s": _svg('<path d="M4 6h16M4 12h16M4 18h10"/>', 14),
    "doc": _svg('<path d="M6 3h9l4 4v14H6z"/><path d="M9 14l2 2 4-4"/>', 14),
    "exit": _svg('<path d="M9 21H4V3h5M16 17l5-5-5-5M21 12H9"/>'),
    "history": _svg('<path d="M3 12a9 9 0 1 0 3-6.7L3 8M3 3v5h5M12 8v4l3 2"/>'),
    "chart": _svg('<path d="M4 20V10M10 20V4M16 20v-8M22 20H2"/>'),
    "logo": _svg('<path d="M3 17V7l9-4 9 4v10l-9 4z"/><path d="M12 3v18M3 7l9 4 9-4"/>', 20),
}

# ───────────────────────────── CSS ─────────────────────────────
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&display=swap');
:root{
  --bg:#f6f3ec; --card:#fffdf8; --line:#e4dfd2; --ink:#23262a; --muted:#6e7176;
  --green:#1f4d36; --green-soft:#dcebe1; --amber:#c58a12; --amber-soft:#f7e8c4;
  --red:#b3261e; --red-soft:#f6dcd9; --gray:#d9d6cd;
}
html,body,[class*="css"],.stApp{font-family:'IBM Plex Sans',system-ui,sans-serif;color:var(--ink);}
.stApp{background:var(--bg);}
#MainMenu,footer,header[data-testid="stHeader"],[data-testid="stSidebarCollapseButton"],
[data-testid="stSidebarCollapsedControl"],[data-testid="stToolbar"]{display:none !important;}
.block-container{max-width:none;padding:1.1rem 1.6rem 1rem 1.6rem;}
div[data-testid="stVerticalBlock"]{gap:.7rem;}

/* sidebar */
section[data-testid="stSidebar"]{background:#17261e;width:220px !important;min-width:220px !important;border-right:none;}
section[data-testid="stSidebar"] > div{padding:0;}
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"]{padding:0;}
.yf-side{display:flex;flex-direction:column;height:calc(100vh - 2px);padding:18px 12px 14px 12px;}
.yf-brand{display:flex;align-items:center;gap:10px;padding:0 8px 18px 8px;color:#fff;}
.yf-brand .mark{width:32px;height:32px;border-radius:7px;background:#2f6b4a;display:flex;align-items:center;justify-content:center;}
.yf-brand b{font-size:17px;font-weight:700;letter-spacing:.2px;}
.yf-nav{display:flex;align-items:center;gap:10px;padding:8px 10px;margin:1px 0;border-radius:6px;
  color:#8fa396;font-size:13px;font-weight:500;border-left:3px solid transparent;cursor:default;}
.yf-nav.active{background:#244435;color:#fff;border-left-color:#7fd1a1;}
.yf-spacer{flex:1;}
.yf-status{display:flex;align-items:center;gap:8px;padding:9px 10px;border-top:1px solid #2a3d32;color:#b9c8bd;font-size:12px;}
.dot{width:8px;height:8px;border-radius:50%;background:#4fc17f;box-shadow:0 0 0 3px rgba(79,193,127,.2);flex:none;}

/* header */
.yf-head{display:flex;justify-content:space-between;align-items:flex-end;}
.yf-head h1{font-size:22px;font-weight:700;margin:0;padding:0;line-height:1.2;color:var(--ink);}
.yf-head p{margin:2px 0 0 0;font-size:13px;color:var(--muted);}
.yf-right{display:flex;align-items:center;gap:12px;font-size:12.5px;color:var(--muted);}
.live{display:flex;align-items:center;gap:7px;border:1px solid var(--line);background:var(--card);
  padding:5px 10px;border-radius:999px;color:var(--green);font-weight:600;font-size:12px;}

/* cards (st.container(border=True)) */
div[data-testid="stVerticalBlockBorderWrapper"]{background:var(--card);border:1px solid var(--line) !important;
  border-radius:8px;box-shadow:0 1px 0 rgba(35,38,42,.04);padding:.15rem .25rem;}
.card-h{display:flex;justify-content:space-between;align-items:center;margin-bottom:2px;}
.card-h h3{font-size:14px;font-weight:600;margin:0;padding:0;color:var(--ink);}
.card-h a,.lnk{font-size:12px;color:var(--green);text-decoration:none;font-weight:500;}
.card-h a:hover,.lnk:hover{text-decoration:underline;}

/* KPI */
.kpi{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:11px 13px;
  border-top:3px solid var(--tone,var(--green));}
.kpi .top{display:flex;justify-content:space-between;align-items:center;color:var(--muted);font-size:12px;font-weight:500;}
.kpi .ic{color:var(--tone,var(--green));opacity:.85;}
.kpi .val{font-size:26px;font-weight:700;line-height:1.15;margin:5px 0 2px 0;font-variant-numeric:tabular-nums;}
.kpi .val small{font-size:14px;font-weight:500;color:var(--muted);}
.kpi .sub{font-size:11.5px;color:var(--tone,var(--green));font-weight:500;}

/* table */
table.yf{width:100%;border-collapse:collapse;font-size:12.8px;font-variant-numeric:tabular-nums;}
table.yf th{text-align:left;font-weight:500;color:var(--muted);font-size:11.5px;padding:7px 8px;border-bottom:1px solid var(--line);}
table.yf td{padding:9px 8px;border-bottom:1px solid #efebe0;}
table.yf tr:last-child td{border-bottom:none;}
table.yf tr:hover td{background:#faf7ef;}
table.yf .veh{font-weight:600;letter-spacing:.3px;}
table.yf .pos{display:inline-block;min-width:24px;text-align:center;font-weight:600;background:#efebe0;border-radius:4px;padding:1px 5px;}
.pill{display:inline-block;padding:2px 9px;border-radius:999px;font-size:11.5px;font-weight:600;}
.empty{padding:22px 8px;text-align:center;color:var(--muted);font-size:13px;}

/* inputs */
div[data-testid="stTextInput"] input,div[data-baseweb="select"] > div{background:#fff !important;border-color:var(--line) !important;
  border-radius:6px !important;font-size:13px !important;min-height:36px;}
div[data-testid="stTextInput"] label,div[data-testid="stSelectbox"] label{display:none;}

/* occupancy */
.occ-n{font-size:22px;font-weight:700;font-variant-numeric:tabular-nums;}
.occ-n small{font-size:13px;font-weight:500;color:var(--muted);}
.bar{height:8px;background:#ebe7dc;border-radius:999px;overflow:hidden;margin:6px 0 4px 0;}
.bar > i{display:block;height:100%;background:var(--green);border-radius:999px;}
.occ-meta{display:flex;justify-content:space-between;font-size:12px;color:var(--muted);}
.yard{background:#eeeadf;border:1px dashed #cfc9b8;border-radius:8px;padding:10px;margin-top:10px;}
.row{display:grid;grid-template-columns:repeat(6,1fr);gap:6px;}
.lane{height:20px;margin:7px 0;display:flex;align-items:center;justify-content:center;font-size:10px;color:#9b9686;
  letter-spacing:1.5px;background:repeating-linear-gradient(90deg,transparent 0 12px,#cfc9b8 12px 22px) center/100% 2px no-repeat;}
.lane span{background:#eeeadf;padding:0 8px;}
.slot{height:50px;border-radius:5px;display:flex;flex-direction:column;align-items:center;justify-content:center;
  font-size:12px;font-weight:600;border:1px solid transparent;}
.slot em{font-style:normal;font-size:9.5px;font-weight:500;opacity:.85;}
.slot.a{background:var(--green-soft);color:#1f5a3c;border-color:#b7d5c2;}
.slot.o{background:var(--amber-soft);color:#7a5200;border-color:#e6cd8f;}
.slot.b{background:var(--gray);color:#7b7a73;border-color:#c5c1b5;
  background-image:repeating-linear-gradient(45deg,transparent 0 6px,rgba(0,0,0,.05) 6px 8px);}
.legend{display:flex;gap:14px;margin-top:9px;font-size:11.5px;color:var(--muted);}
.legend i{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:5px;vertical-align:-1px;}

/* timeline */
.tl{position:relative;margin:6px 0 0 0;padding-left:2px;}
.tl:before{content:"";position:absolute;left:13px;top:8px;bottom:8px;width:1px;background:var(--line);}
.tl-i{display:flex;gap:11px;align-items:flex-start;padding:6px 0;position:relative;}
.tl-ic{width:26px;height:26px;border-radius:50%;background:var(--card);border:1px solid var(--line);
  display:flex;align-items:center;justify-content:center;color:var(--green);flex:none;z-index:1;}
.tl-t{font-size:12.8px;line-height:1.3;}
.tl-t small{display:block;color:var(--muted);font-size:11.5px;font-variant-numeric:tabular-nums;}

/* alerts */
.al{display:flex;justify-content:space-between;align-items:center;padding:9px 10px;margin:6px 0 0 0;border-radius:6px;
  background:var(--bg-t);border-left:3px solid var(--c);}
.al b{font-size:13px;letter-spacing:.3px;}
.al .meta{font-size:12px;color:var(--muted);margin-top:1px;font-variant-numeric:tabular-nums;}
.al .st{font-size:11.5px;font-weight:600;color:var(--c);}
.al.red{--c:var(--red);--bg-t:#fbeeec;} .al.amber{--c:var(--amber);--bg-t:#fbf4e0;}
.al .r{text-align:right;display:flex;flex-direction:column;gap:3px;align-items:flex-end;}
</style>
"""

# ───────────────────────────── Helpers ─────────────────────────────
def html(s: str) -> None:
    """Render HTML safely: strip per-line indentation so Markdown never treats it as a code block."""
    st.markdown("".join(line.strip() for line in s.splitlines()), unsafe_allow_html=True)


def pill(status: str) -> str:
    fg, bg = PILL.get(status, ("#444", "#eee"))
    return f'<span class="pill" style="color:{fg};background:{bg}">{status}</span>'


# ───────────────────────────── Sections ─────────────────────────────
def render_sidebar() -> None:
    items = [("Overview", "grid", True), ("Vehicle Entry", "truck", False), ("Queue Management", "queue", False),
             ("Parking Yard", "grid", False), ("Gate Exit", "exit", False), ("Vehicle History", "history", False),
             ("Analytics", "chart", False)]
    nav = "".join(f'<div class="yf-nav{" active" if on else ""}">{ICON[i]}<span>{n}</span></div>' for n, i, on in items)
    with st.sidebar:
        html(f"""
        <div class="yf-side">
          <div class="yf-brand"><div class="mark">{ICON["logo"]}</div><b>YardFlow</b></div>
          {nav}
          <div class="yf-spacer"></div>
          <div class="yf-status"><span class="dot"></span>Yard System Online</div>
        </div>""")


def render_header() -> None:
    today = datetime.now().strftime("%a, %d %b %Y")
    html(f"""
    <div class="yf-head">
      <div><h1>Yard Overview</h1><p>Monitor vehicle movement and yard operations.</p></div>
      <div class="yf-right"><span>{today}</span><span class="live"><span class="dot"></span>Live Operations</span></div>
    </div>""")


def render_kpis() -> None:
    kpis = [
        ("Vehicles Inside", "24", "", "+4 today", "truck", "var(--green)"),
        ("Vehicles in Queue", "8", "", "2 waiting over 30m", "queue", "var(--amber)"),
        ("Available Slots", "12", " / 36", "67% occupied", "grid", "var(--green)"),
        ("Avg. Turnaround", "2h 18m", "", "−12m vs yesterday", "clock", "var(--green)"),
        ("Detention Risk", "3", " vehicles", "1 overdue · 2 near limit", "alert", "var(--red)"),
    ]
    for col, (label, val, unit, sub, ic, tone) in zip(st.columns(5), kpis):
        with col:
            html(f"""<div class="kpi" style="--tone:{tone}">
              <div class="top"><span>{label}</span><span class="ic">{ICON[ic]}</span></div>
              <div class="val">{val}<small>{unit}</small></div><div class="sub">{sub}</div></div>""")


def render_queue() -> None:
    with st.container(border=True):
        html('<div class="card-h"><h3>Vehicle Queue</h3><a href="#">View all</a></div>')
        c1, c2 = st.columns([2, 1])
        q = c1.text_input("Search", placeholder="Search vehicle number or carrier", key="q")
        status = c2.selectbox("Status", ["All statuses"] + list(PILL), key="status")

        rows = [r for r in QUEUE
                if (not q or q.lower() in r["vehicle"].lower() or q.lower() in r["carrier"].lower())
                and (status == "All statuses" or r["status"] == status)]
        if not rows:
            html('<div class="empty">No vehicles match these filters. Clear the search or choose another status.</div>')
            return
        body = "".join(
            f'<tr><td class="veh">{r["vehicle"]}</td><td>{r["carrier"]}</td><td>{r["arrival"]}</td>'
            f'<td><span class="pos">{r["position"]}</span></td><td>{pill(r["status"])}</td><td>{r["dwell"]}</td></tr>'
            for r in rows)
        html(f"""<table class="yf"><thead><tr><th>Vehicle</th><th>Carrier</th><th>Arrival</th>
          <th>Position</th><th>Status</th><th>Dwell</th></tr></thead><tbody>{body}</tbody></table>""")


def render_occupancy() -> None:
    pct = round(OCCUPIED / TOTAL * 100)
    cell = lambda sid, s: f'<div class="slot {s}">{sid}<em>{ {"a": "Free", "o": "In use", "b": "Blocked"}[s] }</em></div>'
    row_a = "".join(cell(*s) for s in SLOTS[:6])
    row_b = "".join(cell(*s) for s in SLOTS[6:])
    with st.container(border=True):
        html(f"""
        <div class="card-h"><h3>Yard Occupancy</h3><span class="lnk">Zone A–B</span></div>
        <div class="occ-n">{OCCUPIED} <small>/ {TOTAL} slots occupied</small></div>
        <div class="bar"><i style="width:{pct}%"></i></div>
        <div class="occ-meta"><span>{pct}% occupancy</span><span>{TOTAL - OCCUPIED} available</span></div>
        <div class="yard">
          <div class="row">{row_a}</div>
          <div class="lane"><span>DRIVE LANE</span></div>
          <div class="row">{row_b}</div>
        </div>
        <div class="legend">
          <span><i style="background:#b7d5c2"></i>Available</span>
          <span><i style="background:#e6cd8f"></i>Occupied</span>
          <span><i style="background:#c5c1b5"></i>Blocked</span>
        </div>""")


def render_activity() -> None:
    icon_for = {"slot": "slot", "enter": "enter", "queue": "queue_s", "doc": "doc"}
    items = "".join(
        f'<div class="tl-i"><div class="tl-ic">{ICON[icon_for[k]]}</div>'
        f'<div class="tl-t">{text}<small>{t}</small></div></div>' for t, text, k in ACTIVITY)
    with st.container(border=True):
        html(f'<div class="card-h"><h3>Recent Activity</h3><a href="#">View log</a></div><div class="tl">{items}</div>')


def render_alerts() -> None:
    items = "".join(
        f'<div class="al {a["level"]}"><div><b>{a["vehicle"]}</b><div class="meta">Dwell {a["dwell"]}</div></div>'
        f'<div class="r"><span class="st">{a["label"]}</span><a class="lnk" href="#">View vehicle</a></div></div>'
        for a in ALERTS)
    with st.container(border=True):
        html(f'<div class="card-h"><h3>Detention Alerts</h3><span class="lnk" style="color:var(--muted)">Threshold 3h</span></div>{items}')


# ───────────────────────────── Main ─────────────────────────────
def main() -> None:
    st.markdown(CSS, unsafe_allow_html=True)
    render_sidebar()
    render_header()
    render_kpis()

    left, right = st.columns([1.75, 1], gap="medium")
    with left:
        render_queue()
    with right:
        render_occupancy()

    b1, b2 = st.columns(2, gap="medium")
    with b1:
        render_activity()
    with b2:
        render_alerts()


main()