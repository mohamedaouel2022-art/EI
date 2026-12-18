from pathlib import Path
import os

import streamlit as st

# Resolve all project files from the repository root, regardless of the
# directory from which Streamlit Cloud starts the process.
ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)

st.set_page_config(
    page_title="World Trade & Policy Monitor",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
      :root { color-scheme: light; }
      html, body, [data-testid="stAppViewContainer"], .stApp {
        background: #ffffff !important;
        color: #273444 !important;
      }
      [data-testid="stHeader"] { background: #ffffff !important; }
      [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"],
      footer, [data-testid="stToolbar"] { display: none !important; }
      .block-container { max-width: 1500px; padding: 1.2rem 2rem 2rem !important; }
      [data-testid="stTabs"] button { font-weight: 600; }
      [data-testid="stMetric"] { background: #fff; border: 1px solid #dce2e8;
        border-radius: 8px; padding: 14px 16px; }
      div[data-testid="stVerticalBlockBorderWrapper"] {
        border-color: #dce2e8 !important; border-radius: 8px !important;
      }
    </style>
    """,
    unsafe_allow_html=True,
)

if "lang" not in st.session_state:
    st.session_state["lang"] = "en"

# Fail with a visible, actionable message instead of leaving a blank app if
# a required file was not uploaded to the repository.
required_files = [
    ROOT / "views" / "trade.py",
    ROOT / "lib" / "countries.py",
    ROOT / "lib" / "i18n.py",
    ROOT / "data" / "trade.json",
    ROOT / "data" / "countries.json",
    ROOT / "assets" / "trade" / "index.html",
]
missing = [str(path.relative_to(ROOT)) for path in required_files if not path.is_file()]
if missing:
    st.error("The deployment is missing required project files:")
    st.code("\n".join(missing))
    st.stop()

try:
    page = st.Page("views/trade.py", title="World Trade & Policy Monitor", default=True)
    st.navigation([page], position="hidden").run()
except Exception as exc:
    st.error("The World Trade & Policy Monitor could not start.")
    st.exception(exc)
