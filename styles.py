"""Page CSS: explicit dark-on-light colours so text is readable in any browser theme."""

APP_CSS = """<style>
.stApp {background:#f4f6f8; color:#102a43}
h1,h2,h3,h4,label,p,li,[data-testid="stWidgetLabel"] p {color:#102a43 !important}
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {color:#486581 !important}
input, textarea {color:#102a43 !important; background:#fff !important}
[data-baseweb="popover"] li, [data-baseweb="popover"] li * {color:#102a43 !important}
.stButton>button, .stFormSubmitButton>button {background:#1f4e79; color:#fff !important; border:0;
    border-radius:10px; font-weight:600; padding:.5rem 1rem}
.stButton>button p, .stFormSubmitButton>button p {color:#fff !important}
[data-testid="stMetric"] {background:#fff; border:1px solid #d9e2ec; border-radius:12px; padding:.7rem 1rem}
[data-testid="stMetric"] * {white-space:normal !important; overflow:visible !important; text-overflow:clip !important}
[data-testid="stMetricLabel"] p {color:#334e68 !important}
[data-testid="stMetricValue"], [data-testid="stMetricValue"] * {color:#102a43 !important; font-size:1.7rem !important}
[data-testid="stSidebar"] {background:#fff; border-right:1px solid #d9e2ec}
.hero {background:linear-gradient(135deg,#102a43,#1f4e79); padding:1.4rem 2rem; border-radius:14px; margin-bottom:1rem}
.hero h1 {color:#fff !important; margin:0; font-size:2rem}
.hero p {color:#e3f2fd !important; margin:.3rem 0 0 0}
.info-box {background:#e9f7ef; border-left:5px solid #2f9e6b; color:#14532d; padding:.9rem 1rem; border-radius:8px; margin:.5rem 0}
.info-box strong {color:#14532d !important}
.demo-banner {background:#fff4d6; border-left:5px solid #d9a400; color:#5c4400; padding:.6rem 1rem;
    border-radius:8px; margin-bottom:.8rem; font-size:.92rem}
.place-chip {background:#fff; border:1px solid #bcccdc; border-radius:10px; padding:.45rem .8rem;
    margin:.2rem 0 .6rem 0; color:#102a43; font-size:.93rem}
.place-chip .tag {font-weight:700; margin-right:.4rem}
.place-chip .start {color:#1b7f4b} .place-chip .dest {color:#b42318} .place-chip .sub {color:#486581}
.emergency {background:#fff1f0; border:1px solid #f5b5ae; border-radius:10px; padding:.7rem .9rem;
    color:#7a1c14; font-size:.9rem}
.emergency b {color:#7a1c14}
</style>"""
