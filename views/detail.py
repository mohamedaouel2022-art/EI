import pandas as pd
import streamlit as st

from lib.countries import countries_or_stop, is_favorite, load_detail, toggle_favorite
from lib.i18n import country_name, fmt_int, lang, region_label, t

countries = countries_or_stop()
by_code = {c["code"]: c for c in countries}
codes = sorted(by_code, key=lambda x: country_name(by_code[x]).lower())

selected = st.session_state.get("selected_country")
default_idx = codes.index(selected) if selected in by_code else 0
code = st.selectbox(
    t("country"),
    codes,
    index=default_idx,
    format_func=lambda x: country_name(by_code[x]),
)
st.session_state["selected_country"] = code

try:
    d = load_detail(code)
except Exception as exc:
    st.error(t("load_one_err"))
    st.caption(t("details_err", exc=exc))
    st.stop()
if not d:
    st.warning(t("no_data"))
    st.stop()

name = country_name(by_code[code])
fr = (d.get("translations") or {}).get("fra") or {}
official = (fr.get("official") if lang() == "fr" else None) or d["name"].get("official", "")
left, right = st.columns([1, 2], gap="large")

with left:
    flag = (d.get("flags") or {}).get("png")
    if flag:
        st.image(flag, width="stretch")
    fav = is_favorite(code)
    if st.button(t("fav_btn_remove") if fav else t("fav_btn_add")):
        toggle_favorite(code)
        st.rerun()
    gm = (d.get("maps") or {}).get("googleMaps")
    if gm:
        st.link_button(t("gmaps"), gm)

with right:
    st.title(name, anchor=False)
    st.caption(official)
    m1, m2, m3 = st.columns(3)
    m1.metric(t("population"), fmt_int(d.get("population", 0)))
    m2.metric(t("area_km2"), fmt_int(d.get("area", 0)))
    m3.metric(t("capital"), ", ".join(d.get("capital") or []) or "—")

    langs = ", ".join(sorted((d.get("languages") or {}).values())) or "—"
    curs = ", ".join(
        f"{v.get('name')} ({v.get('symbol', '')})".replace(" ()", "")
        for v in (d.get("currencies") or {}).values()
    ) or "—"
    yes, no = t("yes"), t("no")
    st.write(f"**{t('region')} :** {region_label(d.get('region', '—'))} · {d.get('subregion', '—')}"
             if lang() == "fr" else
             f"**{t('region')}:** {d.get('region', '—')} · {d.get('subregion', '—')}")
    st.write(f"**{t('languages_lbl')} :** {langs}" if lang() == "fr" else f"**{t('languages_lbl')}:** {langs}")
    st.write(f"**{t('currencies_lbl')} :** {curs}" if lang() == "fr" else f"**{t('currencies_lbl')}:** {curs}")
    tz = ", ".join(d.get("timezones") or []) or "—"
    st.write(f"**{t('timezones_lbl')} :** {tz}" if lang() == "fr" else f"**{t('timezones_lbl')}:** {tz}")
    st.write(
        f"**{t('independent')} :** {yes if d.get('independent') else no} · "
        f"**{t('un_member')} :** {yes if d.get('unMember') else no}"
        if lang() == "fr" else
        f"**{t('independent')}:** {yes if d.get('independent') else no} · "
        f"**{t('un_member')}:** {yes if d.get('unMember') else no}"
    )

latlng = d.get("latlng") or []
if len(latlng) == 2:
    st.subheader(t("location"), anchor=False)
    st.map(pd.DataFrame({"lat": [latlng[0]], "lon": [latlng[1]]}), zoom=3, size=40000)

borders = d.get("borders") or []
if borders:
    st.subheader(t("borders"), anchor=False)
    cols = st.columns(min(len(borders), 6))
    for i, b in enumerate(borders):
        if b not in by_code:
            continue
        with cols[i % len(cols)]:
            if st.button(country_name(by_code[b]), key=f"b_{b}", width="stretch"):
                st.session_state["selected_country"] = b
                st.rerun()
