"""Standalone launcher for the bundled interactive trade map."""
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

ROOT = Path(__file__).resolve().parent
EXPLORER = ROOT / "assets" / "trade" / "index.html"

st.set_page_config(page_title="World Trade Currents", layout="wide")

try:
    html = EXPLORER.read_text(encoding="utf-8").replace("__MAP_LANG__", "en")
    components.html(html, height=900, scrolling=True)
except OSError as exc:
    st.error("The interactive trade map could not be loaded.")
    st.exception(exc)
