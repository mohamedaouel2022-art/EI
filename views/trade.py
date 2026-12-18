from __future__ import annotations

import json
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from lib import i18n

DATA_PATH = Path("data/trade.json")
MAP_PATH = Path("assets/trade/index.html")


@st.cache_data
def load_trade() -> tuple[dict | None, str | None]:
    if not DATA_PATH.exists():
        return None, "data/trade.json introuvable."
    try:
        return json.loads(DATA_PATH.read_text(encoding="utf-8")), None
    except Exception as exc:
        return None, f"data/trade.json invalide : {exc}"


def _render_map(height: int = 860) -> None:
    if not MAP_PATH.exists():
        st.warning("Carte indisponible (assets/trade/index.html manquant).")
        return
    html = MAP_PATH.read_text(encoding="utf-8")
    lang_code = "fr" if i18n.lang() == "fr" else "en"
    html = html.replace("__MAP_LANG__", lang_code)
    if hasattr(st, "iframe"):
        st.iframe(html, height=height)
    else:
        components.html(html, height=height, scrolling=True)


def show() -> None:
    st.title(i18n.t("trade_title"))
    st.caption("Trade flows, economic indicators and policy events")

    data, err = load_trade()
    if err or not data:
        st.error("Impossible de charger les données commerciales.")
        if err:
            st.code(err)
        return

    years: list[int] = data.get("years", [])
    prelim_year = data.get("prelim")
    countries: list[dict] = data.get("countries", [])
    ind_map: dict = data.get("ind", {})
    bilateral: dict = data.get("bilateral", {})
    events: list[dict] = data.get("events", [])

    id_to_name = {c["id"]: c["name"] for c in countries}
    name_to_id = {c["name"]: c["id"] for c in countries}
    all_names = [c["name"] for c in countries]

    tab_map, tab_data, tab_sanc = st.tabs(
        [i18n.t("tab_map"), i18n.t("tab_data"), i18n.t("tab_sanc")]
    )

    # 1. Interactive map
    with tab_map:
        st.caption(i18n.t("map_caption"))
        _render_map(height=920)

    # 2. Data explorer
    with tab_data:
        st.subheader(i18n.t("ind_over_time"))
        c1, c2 = st.columns([3, 1])
        default_picks = [
            n
            for n in ["United States", "China", "Germany", "Japan", "Canada", "Argentina"]
            if n in all_names
        ]
        with c1:
            picked_names = st.multiselect(
                i18n.t("countries"),
                options=all_names,
                default=default_picks or all_names[:4],
            )
        with c2:
            metric_key = st.selectbox(
                i18n.t("indicator"),
                options=["gdp", "x", "m"],
                format_func=lambda k: {
                    "gdp": i18n.t("ind_gdp"),
                    "x": i18n.t("ind_x"),
                    "m": i18n.t("ind_m"),
                }[k],
            )

        if not picked_names:
            st.info(i18n.t("choose_one"))
        else:
            rows = []
            for name in picked_names:
                cid = name_to_id[name]
                series = ind_map.get(cid, {}).get(metric_key, [])
                for yr, val in zip(years, series):
                    if val is not None:
                        rows.append({"Year": yr, "Country": name, "Value": val})
            if rows:
                df = pd.DataFrame(rows)
                chart = (
                    alt.Chart(df)
                    .mark_line()
                    .encode(
                        x=alt.X("Year:O", title=i18n.t("year")),
                        y=alt.Y("Value:Q", title=i18n.t("indicator")),
                        color="Country:N",
                        strokeDash="Country:N",
                    )
                    .properties(height=360)
                )
                st.altair_chart(chart, use_container_width=True)

        if prelim_year:
            st.caption(i18n.t("prelim", year=prelim_year))

        st.divider()
        st.subheader(i18n.t("top_partners"))
        p1, p2, p3 = st.columns([2, 2, 2])
        with p1:
            partner_country = st.selectbox(
                i18n.t("country"),
                options=all_names,
                index=all_names.index("United States") if "United States" in all_names else 0,
                key="partner_country",
            )
        with p2:
            yr_sel = st.slider(
                i18n.t("year"),
                min_value=min(years) if years else 1990,
                max_value=max(years) if years else 2025,
                value=max(years) if years else 2025,
                key="partner_year",
            )
        with p3:
            direction = st.radio(
                i18n.t("direction"),
                options=["x", "m"],
                format_func=lambda d: i18n.t("dir_x") if d == "x" else i18n.t("dir_m"),
                horizontal=True,
            )

        cid = name_to_id[partner_country]
        flows = bilateral.get(str(yr_sel), {}).get(cid, {}).get(direction, {})
        if not flows:
            st.info(
                i18n.t(
                    "no_flow",
                    name=partner_country,
                    year=yr_sel,
                    direction=i18n.t("dir_x") if direction == "x" else i18n.t("dir_m"),
                )
            )
        else:
            partner_rows = [
                {"Partner": id_to_name.get(k, k), "US$ bn": v}
                for k, v in flows.items()
                if v is not None
            ]
            partner_df = pd.DataFrame(partner_rows).sort_values("US$ bn", ascending=False).head(10)
            bar = (
                alt.Chart(partner_df)
                .mark_bar()
                .encode(
                    x=alt.X("US$ bn:Q"),
                    y=alt.Y("Partner:N", sort="-x", title=i18n.t("partner")),
                )
                .properties(height=320)
            )
            st.altair_chart(bar, use_container_width=True)
        st.caption(i18n.t("bilateral"))

    # 3. Sanctions & tariffs
    with tab_sanc:
        st.write(i18n.t("sanc_intro"))
        type_filter = st.multiselect(
            i18n.t("ev_type"),
            options=["tariff", "sanctions"],
            default=["tariff", "sanctions"],
            format_func=lambda k: i18n.t("ev_tariff") if k == "tariff" else i18n.t("ev_sanctions"),
        )
        filtered = [e for e in events if e.get("type") in type_filter]
        if not filtered:
            st.info(i18n.t("ev_none"))
        for ev in filtered:
            with st.container(border=True):
                st.markdown(f"**{ev.get('title', '')}**")
                st.caption(
                    i18n.t("ev_tariff") if ev.get("type") == "tariff" else i18n.t("ev_sanctions")
                )
                st.write(ev.get("summary", ""))
                corridors = ev.get("corridors", [])
                if corridors:
                    st.caption(i18n.t("ev_corridors"))
                    st.dataframe(pd.DataFrame(corridors), use_container_width=True, hide_index=True)
