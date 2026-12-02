"""YardFlow design system and shared Streamlit component styles."""

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');

:root{
  --bg:#F4F1E9;
  --surface-solid:#FFFFFF;
  --surface-glass:rgba(255,255,255,.68);
  --surface-glass-strong:rgba(255,255,255,.78);
  --surface-edge:rgba(255,255,255,.82);
  --line:rgba(29,36,40,.10);
  --ink:#1D2428;
  --muted:#6A7076;
  --forest:#1F4D36;
  --forest-deep:#173D2A;
  --forest-soft:#E2EDE4;
  --amber:#C58A12;
  --amber-soft:#F8EDD5;
  --red:#B3261E;
  --red-soft:#F8E6E3;
  --slate:#65727B;
  --slate-soft:#E9EEF0;
  --gray:#D8D8D1;
  --glass-blur:blur(14px) saturate(135%);
  --shadow-card:0 1px 2px rgba(29,36,40,.04),0 10px 28px rgba(29,36,40,.06);
  --shadow-raised:0 4px 14px rgba(29,36,40,.10);
  --radius-card:15px;
  --radius-control:10px;
  --space-1:4px;
  --space-2:8px;
  --space-3:12px;
  --space-4:16px;
  --space-5:20px;
  --space-6:24px;
}

html,body,[class*="css"],.stApp{
  font-family:Manrope,Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif;
  color:var(--ink);
}
.stApp{
  background:
    radial-gradient(800px 520px at 84% 3%,rgba(31,77,54,.055),transparent 72%),
    radial-gradient(620px 420px at 7% 55%,rgba(197,138,18,.045),transparent 70%),
    var(--bg);
}
#MainMenu,footer,header[data-testid="stHeader"],[data-testid="stSidebarCollapseButton"],
[data-testid="stSidebarCollapsedControl"],[data-testid="stToolbar"]{display:none !important;}
.block-container{max-width:1560px;padding:24px 32px 36px;margin:0 auto;}
div[data-testid="stVerticalBlock"]{gap:var(--space-4);}
div[data-testid="stHorizontalBlock"]{align-items:stretch;gap:var(--space-4);}
div[data-testid="stHorizontalBlock"] > div[data-testid="column"]{min-width:0;}

/* Deep-green glass sidebar */
section[data-testid="stSidebar"]{
  width:252px !important;min-width:252px !important;
  background:rgba(31,77,54,.97);backdrop-filter:var(--glass-blur);
  border-right:1px solid rgba(255,255,255,.12);
}
section[data-testid="stSidebar"] > div{padding:18px 14px;}
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"]{padding:0;}
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] > div[data-testid="stVerticalBlock"]{
  min-height:calc(100vh - 40px);
}
.yf-brand{
  display:flex;align-items:center;gap:11px;padding:6px 10px 24px;
  color:#fff;font-size:17px;font-weight:800;letter-spacing:-.4px;
}
.yf-brand .mark{
  width:36px;height:36px;border-radius:11px;background:#E2EDE4;color:var(--forest);
  display:flex;align-items:center;justify-content:center;flex:none;
}
.yf-brand b{font-size:17px;font-weight:800;letter-spacing:-.4px;}
.yf-nav-icon{
  display:flex;align-items:center;justify-content:center;width:34px;height:38px;
  color:#D2DDD4;border-radius:9px;
}
.yf-nav-icon svg{width:17px;height:17px;stroke-width:1.8;}
section[data-testid="stSidebar"] [data-testid="stButton"]{margin:0;}
section[data-testid="stSidebar"] [data-testid="stButton"] button{
  min-height:40px;padding:0 11px;border:1px solid transparent !important;
  border-radius:9px;background:transparent !important;color:#D2DDD4 !important;
  font-size:12.5px;font-weight:600;text-align:left;justify-content:flex-start;
  box-shadow:none !important;transition:background .15s ease,color .15s ease,border-color .15s ease;
}
section[data-testid="stSidebar"] [data-testid="stButton"] button:hover{
  background:rgba(255,255,255,.08) !important;color:#fff !important;
}
section[data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"]{
  background:rgba(255,255,255,.13) !important;color:#fff !important;
  border-left:3px solid #D9B65E !important;font-weight:700;
}
.yf-sidebar-spacer{height:1px;}
section[data-testid="stSidebar"] [data-testid="stElementContainer"]:has(.yf-sidebar-spacer){flex:1;}
.yf-side-status{
  display:flex;align-items:center;gap:9px;padding:10px 11px;margin:8px 2px 2px;
  border:1px solid rgba(255,255,255,.15);border-radius:999px;
  background:rgba(255,255,255,.08);color:#ECF2ED;font-size:11.5px;font-weight:600;
}
.yf-or-capture{
  display:flex;align-items:center;gap:10px;margin:6px 0;
  color:var(--muted);font-size:11px;font-weight:600;
}
.yf-or-capture:before,.yf-or-capture:after{
  content:"";height:1px;flex:1;background:rgba(29,36,40,.10);
}
.dot{
  width:8px;height:8px;border-radius:50%;background:#76D39C;
  box-shadow:0 0 0 3px rgba(118,211,156,.16);flex:none;
}

/* Page header */
.yf-head{
  display:flex;justify-content:space-between;align-items:flex-end;gap:20px;
  padding:0 0 18px;margin:0 0 4px;border-bottom:1px solid rgba(29,36,40,.10);
}
.yf-head h1{
  font-size:24px;font-weight:800;letter-spacing:-.7px;margin:0;
  padding:0;line-height:1.2;color:var(--ink);
}
.yf-head p{margin:6px 0 0;font-size:13px;font-weight:500;color:var(--muted);}
.yf-right{display:flex;align-items:center;gap:13px;font-size:12px;font-weight:600;color:var(--muted);}
.live{
  display:flex;align-items:center;gap:8px;border:1px solid rgba(31,77,54,.14);
  background:rgba(255,255,255,.62);padding:7px 11px;border-radius:999px;
  color:var(--forest);font-weight:700;font-size:11.5px;white-space:nowrap;
}
.live .dot{width:7px;height:7px;}

/* Frosted cards; tables and controls remain opaque */
div[data-testid="stVerticalBlockBorderWrapper"]{
  background:var(--surface-glass);backdrop-filter:var(--glass-blur);
  border:1px solid var(--surface-edge) !important;border-radius:var(--radius-card);
  box-shadow:var(--shadow-card);padding:10px 12px;
}
div[data-testid="stHorizontalBlock"] > div[data-testid="column"] > div[data-testid="stVerticalBlock"]{
  width:100%;
}
.card-h{display:flex;justify-content:space-between;align-items:center;gap:12px;margin:0 0 8px;}
.card-h h3{font-size:14.5px;font-weight:700;letter-spacing:-.2px;margin:0;padding:0;color:var(--ink);}
.card-h a,.lnk{font-size:11.5px;color:var(--forest);text-decoration:none;font-weight:700;}
.card-h a:hover,.lnk:hover{text-decoration:underline;}
h1,h2,h3,h4{color:var(--ink);letter-spacing:-.35px;}
div[data-testid="stSubheader"]{color:var(--ink);font-weight:700;}
div[data-testid="stMarkdownContainer"] p{font-size:13px;line-height:1.55;}

/* KPI cards */
.kpi{
  position:relative;overflow:hidden;min-height:128px;padding:15px 16px 14px;
  background:var(--surface-glass-strong);backdrop-filter:var(--glass-blur);
  border:1px solid var(--surface-edge);border-radius:var(--radius-card);box-shadow:var(--shadow-card);
}
.kpi:before{
  content:"";position:absolute;inset:0 0 auto;height:3px;background:var(--tone,var(--forest));
}
.kpi .top{
  display:flex;justify-content:space-between;align-items:center;gap:8px;
  color:var(--muted);font-size:11.5px;font-weight:600;
}
.kpi .ic{
  display:flex;align-items:center;justify-content:center;width:30px;height:30px;flex:none;
  border-radius:9px;color:var(--tone,var(--forest));
  background:color-mix(in srgb,var(--tone,var(--forest)) 12%,white);
}
.kpi .ic svg{width:16px;height:16px;}
.kpi .val{
  margin:11px 0 4px;font-size:27px;font-weight:800;letter-spacing:-.8px;
  line-height:1.12;font-variant-numeric:tabular-nums;
}
.kpi .val small{font-size:12px;font-weight:600;letter-spacing:0;color:var(--muted);}
.kpi .sub{font-size:11px;color:var(--muted);font-weight:600;}

/* Opaque, compact data tables */
.yf-table-wrap{
  min-height:154px;overflow-x:auto;background:var(--surface-solid);
  border:1px solid rgba(29,36,40,.07);border-radius:11px;
}
table.yf{width:100%;border-collapse:collapse;font-size:12px;font-variant-numeric:tabular-nums;}
table.yf th{
  text-align:left;font-weight:700;color:var(--muted);font-size:11px;
  padding:10px 11px;border-bottom:1px solid rgba(29,36,40,.10);white-space:nowrap;
}
table.yf td{padding:10px 11px;border-bottom:1px solid rgba(29,36,40,.075);vertical-align:middle;}
table.yf tr:last-child td{border-bottom:none;}
table.yf tbody tr{transition:background .14s ease;}
table.yf tbody tr:hover{background:#F8F7F2;}
table.yf th.numeric,table.yf td.numeric{text-align:right;font-variant-numeric:tabular-nums;}
table.yf .veh{font-weight:700;letter-spacing:.15px;color:var(--ink);white-space:nowrap;}
table.yf .pos{
  display:inline-block;min-width:27px;text-align:center;font-weight:700;
  color:#4F5B62;background:#EEF0EF;border-radius:7px;padding:3px 6px;
}
.pill{
  display:inline-block;padding:4px 9px;border-radius:999px;
  font-size:10.5px;font-weight:700;line-height:1.3;white-space:nowrap;
}
.empty{
  display:flex;align-items:center;justify-content:center;min-height:112px;
  padding:18px 12px;text-align:center;color:#555F64;font-size:12.5px;font-weight:500;
}

/* Forms and native widgets */
div[data-testid="stForm"]{
  background:var(--surface-glass);backdrop-filter:var(--glass-blur);
  border:1px solid var(--surface-edge);border-radius:var(--radius-card);
  box-shadow:var(--shadow-card);padding:16px;
}
div[data-testid="stTextInput"] input,div[data-testid="stNumberInput"] input,
div[data-testid="stDateInput"] input,div[data-testid="stTextArea"] textarea,
div[data-baseweb="select"] > div{
  min-height:40px;background:var(--surface-solid) !important;
  border:1px solid #D8D8D1 !important;border-radius:var(--radius-control) !important;
  color:var(--ink) !important;font-size:13px !important;box-shadow:none;
  transition:border-color .14s ease,box-shadow .14s ease;
}
div[data-testid="stTextInput"] label,div[data-testid="stSelectbox"] label,
div[data-testid="stTextArea"] label,div[data-testid="stNumberInput"] label,
div[data-testid="stDateInput"] label{
  color:#4D565C;font-size:11.5px;font-weight:700;padding-bottom:4px;
}
div[data-testid="stFileUploader"] label,div[data-testid="stCameraInput"] label{
  color:#4D565C;font-size:11.5px;font-weight:700;padding-bottom:4px;
}
div[data-testid="stFileUploaderDropzone"]{
  background:rgba(255,255,255,.60);border:1px dashed rgba(31,77,54,.34);
  border-radius:var(--radius-control);transition:border-color .14s ease,background .14s ease;
}
div[data-testid="stFileUploaderDropzone"]:hover{
  background:rgba(255,255,255,.86);border-color:var(--forest);
}
div[data-testid="stImage"] img{border:1px solid rgba(29,36,40,.10);border-radius:12px;}
input:focus-visible,textarea:focus-visible,
div[data-baseweb="select"]:focus-within > div{
  outline:none !important;border-color:var(--forest) !important;
  box-shadow:0 0 0 3px rgba(31,77,54,.16) !important;
}
div[data-testid="stButton"] button,div[data-testid="stFormSubmitButton"] button{
  min-height:40px;padding:0 15px;border:1px solid var(--forest);
  border-radius:var(--radius-control);background:var(--forest);
  color:#fff;font-size:12px;font-weight:700;
  transition:background .14s ease,border-color .14s ease,box-shadow .14s ease;
}
div[data-testid="stButton"] button:hover,div[data-testid="stFormSubmitButton"] button:hover{
  border-color:var(--forest-deep);background:var(--forest-deep);color:#fff;
}
div[data-testid="stButton"] button[kind="secondary"]{
  border-color:rgba(31,77,54,.22);background:rgba(255,255,255,.48);
  color:var(--forest);
}
div[data-testid="stButton"] button[kind="secondary"]:hover{
  border-color:var(--forest);background:rgba(255,255,255,.82);color:var(--forest);
}
div[data-testid="stButton"] button:focus-visible,
div[data-testid="stFormSubmitButton"] button:focus-visible{
  outline:3px solid rgba(31,77,54,.28);outline-offset:2px;
}
section[data-testid="stSidebar"] [data-testid="stButton"] button{
  min-height:39px;padding:0 10px;border:1px solid transparent !important;
  border-radius:9px;background:transparent !important;color:#DDE6DE !important;
  font-size:12px;font-weight:600;justify-content:flex-start;box-shadow:none !important;
}
section[data-testid="stSidebar"] [data-testid="stButton"] button:hover{
  background:rgba(255,255,255,.09) !important;color:#fff !important;
}
section[data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"]{
  background:rgba(255,255,255,.14) !important;color:#fff !important;
  border-left:3px solid #D9B65E !important;font-weight:700;
}
section[data-testid="stSidebar"] [data-testid="stButton"] button:focus-visible{
  outline:3px solid rgba(255,255,255,.48);outline-offset:2px;
}
input[type="radio"],input[type="checkbox"]{accent-color:var(--forest);}
div[data-testid="stRadio"] label,div[data-testid="stCheckbox"] label{
  color:var(--ink);font-size:12.5px;font-weight:600;
}
button[data-baseweb="tab"]{font-family:inherit;color:var(--muted);font-weight:700;}
button[data-baseweb="tab"][aria-selected="true"]{color:var(--forest);}
div[data-testid="stExpander"]{
  background:rgba(255,255,255,.55);border:1px solid rgba(29,36,40,.10);border-radius:12px;
}
div[data-testid="stDataFrame"]{
  border:1px solid rgba(29,36,40,.09);border-radius:12px;overflow:hidden;
}
.stMetric{
  background:var(--surface-glass-strong);backdrop-filter:var(--glass-blur);
  border:1px solid var(--surface-edge);border-radius:13px;padding:13px;
}
[data-testid="stAlert"]{
  border-radius:12px;border:1px solid rgba(29,36,40,.08);font-size:12.5px;
}
[data-testid="stToast"]{
  border-radius:12px;background:rgba(255,255,255,.94);
  backdrop-filter:var(--glass-blur);box-shadow:var(--shadow-raised);
}

/* Yard map, timeline, alerts and charts */
.occ-n{font-size:22px;font-weight:800;letter-spacing:-.6px;font-variant-numeric:tabular-nums;}
.occ-n small{font-size:12px;font-weight:600;letter-spacing:0;color:var(--muted);}
.bar{height:7px;background:#E5E3DB;border-radius:999px;overflow:hidden;margin:9px 0 6px;}
.bar > i{display:block;height:100%;background:var(--forest);border-radius:999px;}
.occ-meta{display:flex;justify-content:space-between;gap:8px;font-size:11px;font-weight:600;color:var(--muted);}
.yard{
  background:rgba(255,255,255,.47);border:1px solid rgba(29,36,40,.08);
  border-radius:11px;padding:11px;margin-top:12px;
}
.row{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:7px;margin-bottom:7px;}
.row:last-child{margin-bottom:0;}
.slot{
  min-width:0;height:52px;border-radius:8px;display:flex;flex-direction:column;
  align-items:center;justify-content:center;font-size:11px;font-weight:800;
  border:1px solid transparent;overflow:hidden;
}
.slot em{
  max-width:100%;padding:0 3px;font-style:normal;font-size:9px;font-weight:600;
  opacity:.88;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;
}
.slot.a{background:#E3EFE5;color:#1F4D36;border-color:#CCDCCC;}
.slot.o{background:#F8EDD5;color:#76510D;border-color:#E9D7AE;}
.slot.b{
  background:#E4E3DC;color:#565C60;border-color:#CBCBC4;
  background-image:repeating-linear-gradient(45deg,transparent 0 6px,rgba(29,36,40,.075) 6px 8px);
}
.drive-lane{
  height:24px;display:flex;align-items:center;justify-content:center;
  margin:5px 0 8px;border-top:1px dashed #C5C6BE;border-bottom:1px dashed #C5C6BE;
  color:#626A6E;font-size:9px;font-weight:800;letter-spacing:.8px;
}
.legend{display:flex;gap:14px;margin-top:11px;font-size:10.5px;font-weight:600;color:#555F64;}
.legend i{display:inline-block;width:9px;height:9px;border-radius:3px;margin-right:5px;vertical-align:-1px;}
.tl{position:relative;margin:7px 0 0;padding-left:2px;}
.tl:before{content:"";position:absolute;left:13px;top:8px;bottom:8px;width:1px;background:rgba(29,36,40,.15);}
.tl-i{display:flex;gap:11px;align-items:flex-start;padding:7px 0;position:relative;}
.tl-ic{
  width:27px;height:27px;border-radius:50%;background:var(--surface-solid);
  border:1px solid rgba(29,36,40,.13);display:flex;align-items:center;
  justify-content:center;color:var(--forest);flex:none;z-index:1;
}
.tl-ic svg{width:14px;height:14px;}
.tl-t{font-size:12px;font-weight:600;line-height:1.4;padding-top:3px;}
.tl-t small{display:block;color:var(--muted);font-size:10.5px;font-weight:500;font-variant-numeric:tabular-nums;}
.al{
  display:flex;justify-content:space-between;align-items:center;gap:12px;padding:10px 11px;
  margin:7px 0 0;border-radius:10px;background:var(--alert-bg);border-left:3px solid var(--alert-color);
}
.al b{font-size:12px;font-weight:800;letter-spacing:.1px;}
.al .meta{font-size:11px;font-weight:500;color:#5E666B;margin-top:2px;font-variant-numeric:tabular-nums;}
.al .st{font-size:10.5px;font-weight:800;color:var(--alert-color);}
.al.red{--alert-color:var(--red);--alert-bg:#F8E6E3;}
.al.amber{--alert-color:#855B0A;--alert-bg:#F8EDD5;}
.al .r{text-align:right;display:flex;flex-direction:column;gap:3px;align-items:flex-end;}
div[data-testid="stVegaLiteChart"],div[data-testid="stArrowVegaLiteChart"]{
  background:transparent !important;border:0 !important;box-shadow:none !important;
}

@media(max-width:1100px){
  .block-container{padding:20px 20px 30px;}
  .kpi{padding:13px;min-height:122px;}
  .kpi .val{font-size:24px;}
}
@media(max-width:760px){
  .block-container{padding:16px 12px 24px;}
  .yf-head{align-items:flex-start;flex-direction:column;gap:12px;padding-bottom:14px;}
  .yf-head h1{font-size:22px;}
  .yf-right{width:100%;justify-content:space-between;}
  .legend{flex-wrap:wrap;gap:8px;}
  .row{gap:4px;}
  .slot{height:45px;font-size:10px;}
  .slot em{font-size:8px;}
  table.yf{font-size:11px;}
  table.yf th,table.yf td{padding:8px 7px;}
}
</style>
"""
