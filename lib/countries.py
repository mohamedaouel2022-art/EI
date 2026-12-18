"""Local data access for countries (reads from data/countries.json)."""

from __future__ import annotations

import json
from pathlib import Path

import streamlit as st

from lib.i18n import fmt_int, t  # noqa: F401  (fmt_int re-exported)

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "countries.json"


@st.cache_data(show_spinner="Loading countries…")
def load_countries() -> list[dict]:
  """Load all countries from the local JSON file."""
  with DATA_FILE.open("r", encoding="utf-8") as f:
    data = json.load(f)
  return sorted(data, key=lambda x: x["name"])


@st.cache_data(show_spinner="Loading country…")
def load_detail(code: str) -> dict | None:
  """Return a detailed record compatible with views/detail.py."""
  for c in load_countries():
    if c["code"] == code:
      return {
          "cca3": c["code"],
          "cca2": c.get("cca2", ""),
          "name": {"common": c["name"], "official": c.get("official", "")},
          "translations": {"fra": {"common": c.get("name_fr", c["name"])}},
          "flags": {"png": c.get("flag", ""), "alt": c.get("flag_alt", "")},
          "population": c.get("population", 0),
          "area": c.get("area", 0.0),
          "region": c.get("region", "—"),
          "subregion": c.get("subregion", "—"),
          "capital": [c["capital"]] if c.get("capital") else [],
          "latlng": c.get("latlng", []),
          "languages": {str(i): lang for i, lang in enumerate(c.get("languages", []))},
          "currencies": {
              str(i): {"name": cur, "symbol": ""}
              for i, cur in enumerate(c.get("currencies", []))
          },
      }
  return None


def toggle_favorite(code: str) -> None:
  favs: set = st.session_state.setdefault("favorites", set())
  favs.symmetric_difference_update({code})


def is_favorite(code: str) -> bool:
  return code in st.session_state.get("favorites", set())


def countries_or_stop() -> list[dict]:
  """Load countries from local file or show an error and stop."""
  try:
    return load_countries()
  except Exception as exc:
    st.error(t("api_error"))
    st.caption(t("details_err", exc=exc))
    if st.button(t("retry")):
      load_countries.clear()
      st.rerun()
    st.stop()
