import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from lib.countries import load_countries
from lib.i18n import lang, t
from lib.theme import BAR, NEUTRAL_SEQ, style

ROOT = Path(__file__).resolve().parent.parent

head, lang_col = st.columns([5, 1], vertical_alignment="center")
with head:
    st.title(t("trade_title"))
    st.caption(
        "Trade flows, economic indicators and policy events"
        if lang() == "en"
        else "Flux commerciaux, indicateurs économiques et événements de politique commerciale"
    )
with lang_col:
    selected_lang = st.segmented_control(
        "Language / Langue",
        options=["EN", "FR"],
        default="FR" if lang() == "fr" else "EN",
        label_visibility="collapsed",
        key="language_switch",
    )
    new_lang = "fr" if selected_lang == "FR" else "en"
    # Streamlit already reruns when the segmented control changes. Updating
    # session state here is sufficient; a second explicit rerun remounts the
    # embedded map iframe and can interrupt its animation/event handlers.
    if new_lang != st.session_state.get("lang", "en"):
        st.session_state["lang"] = new_lang


@st.cache_data
def load_trade() -> dict:
    return json.loads((ROOT / "data" / "trade.json").read_text(encoding="utf-8"))


EXPLORER = ROOT / "assets" / "trade" / "index.html"


@st.cache_data
def load_explorer_html() -> str:
    return EXPLORER.read_text(encoding="utf-8")


def show_explorer(height: int = 820) -> None:
    """Embed the bundled trade map without making the rest of the app fail."""
    import streamlit.components.v1 as components

    try:
        html = load_explorer_html()
    except OSError as exc:
        st.error("The interactive trade map could not be loaded.")
        st.caption(f"Expected file: {EXPLORER}")
        st.exception(exc)
        return

    html = html.replace("__MAP_LANG__", lang())
    html = html.replace(
        '<html lang="en" data-theme="light">',
        f'<html lang="{lang()}" data-theme="light">',
        1,
    )
    components.html(html, height=height, scrolling=True)


explorer, analytics, sanctions = st.tabs([t("tab_map"), t("tab_data"), t("tab_sanc")])

with explorer:
    st.caption(t("map_caption"))
    st.info("Test carte désactivée")
    # show_explorer()

with analytics:
    data = load_trade()
    years = data["years"]
    names = {c["id"]: c["name"] for c in data["countries"]}
    if lang() == "fr":  # use French country names when the API data is available
        try:
            fr = {c["code"]: c["name_fr"] for c in load_countries() if c.get("name_fr")}
            names = {i: fr.get(i, n) for i, n in names.items()}
        except Exception:
            pass
    ids = list(names)

    INDICATORS = {"ind_gdp": "gdp", "ind_x": "x", "ind_m": "m"}

    st.subheader(t("ind_over_time"), anchor=False)
    c1, c2 = st.columns([3, 2])
    chosen = c1.multiselect(
        t("countries"),
        ids,
        default=[i for i in ("USA", "CHN", "DEU", "JPN") if i in names],
        format_func=lambda i: names[i],
        key="trade_countries",
    )
    ind_id = c2.selectbox(t("indicator"), list(INDICATORS), format_func=t, key="trade_ind")
    ind_label = t(ind_id)
    ind_key = INDICATORS[ind_id]

    if chosen:
        frame = pd.DataFrame(
            {
                t("year"): years,
                **{names[i]: data["ind"][i][ind_key] for i in chosen},
            }
        ).melt(t("year"), var_name=t("country"), value_name=ind_label)
        st.plotly_chart(
            style(
                px.line(
                    frame,
                    x=t("year"),
                    y=ind_label,
                    color=t("country"),
                    line_dash=t("country"),
                    color_discrete_sequence=NEUTRAL_SEQ,
                ),
                legend=True,
            ),
            width="stretch",
        )
        if data.get("prelim"):
            st.caption(t("prelim", year=data["prelim"]))
    else:
        st.info(t("choose_one"))

    st.subheader(t("top_partners"), anchor=False)
    p1, p2, p3 = st.columns(3)
    focus = p1.selectbox(
        t("country"),
        ids,
        index=ids.index("USA") if "USA" in ids else 0,
        format_func=lambda i: names[i],
        key="partner_country",
    )
    year = p2.select_slider(t("year"), options=years, value=years[-1])
    direction = p3.radio(
        t("direction"),
        ["dir_x", "dir_m"],
        format_func=t,
        horizontal=True,
        key="trade_dir",
    )
    yi = years.index(year)

    rows = []
    for f in data["flows"]:
        v = f["v"][yi] if yi < len(f["v"]) else None
        if v is None:
            continue
        if direction == "dir_x" and f["e"] == focus:
            rows.append({t("partner"): names.get(f["i"], f["i"]), "US$ bn": v})
        elif direction == "dir_m" and f["i"] == focus:
            rows.append({t("partner"): names.get(f["e"], f["e"]), "US$ bn": v})

    if rows:
        top = pd.DataFrame(rows).nlargest(10, "US$ bn").sort_values("US$ bn")
        st.plotly_chart(
            style(
                px.bar(
                    top,
                    x="US$ bn",
                    y=t("partner"),
                    orientation="h",
                    color_discrete_sequence=[BAR],
                )
            ),
            width="stretch",
        )
        st.caption(t("bilateral"))
    else:
        st.info(t("no_flow", name=names[focus], year=year, direction=t(direction).lower()))


with sanctions:
    data = load_trade()
    years = data["years"]
    flows = {f"{f['e']}>{f['i']}": f["v"] for f in data["flows"]}
    nm = {c["id"]: c["name"] for c in data["countries"]}
    if lang() == "fr":
        try:
            fr_names = {c["code"]: c["name_fr"] for c in load_countries() if c.get("name_fr")}
            nm = {i: fr_names.get(i, n) for i, n in nm.items()}
        except Exception:
            pass

    st.caption(t("sanc_intro"))
    kinds = {"tariff": "ev_tariff", "sanctions": "ev_sanctions"}
    chosen_kinds = st.multiselect(
        t("ev_type"),
        list(kinds),
        default=list(kinds),
        format_func=lambda k: t(kinds[k]),
        key="sanc_kinds",
    )
    events = sorted(
        (e for e in data["events"] if e["type"] in chosen_kinds), key=lambda e: e["year"]
    )
    if not events:
        st.info(t("ev_none"))

    for e in events:
        with st.container(border=True):
            st.markdown(f"**{e['date']} · {e['title']}**")
            st.caption(t(kinds[e["type"]]))
            st.write(e["text"])
            yb, ya = e["before"], e["after"]
            rows = []
            for key in e.get("corridors", []):
                v = flows.get(key)
                if not v or yb not in years or ya not in years:
                    continue
                b, a = v[years.index(yb)], v[years.index(ya)]
                if b is None or a is None:
                    continue
                src, dst = key.split(">")
                rows.append(
                    {
                        t("ev_route"): f"{nm.get(src, src)} → {nm.get(dst, dst)}",
                        t("ev_before", y=yb): round(b, 1),
                        t("ev_after", y=ya): round(a, 1),
                        t("ev_change"): f"{(a - b) / b:+.0%}" if b else "—",
                    }
                )
            if rows:
                st.caption(t("ev_corridors"))
                st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
