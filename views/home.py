import math

import streamlit as st

from lib.countries import countries_or_stop, is_favorite, toggle_favorite
from lib.i18n import country_name, fmt_int, region_label, sort_key, t

PER_PAGE = 12
COLS = 4

st.title(t("home_title"))
st.caption(t("home_caption"))

countries = countries_or_stop()

all_regions = sorted({c["region"] for c in countries if c["region"] != "—"})
all_languages = sorted({l for c in countries for l in c["languages"]})
all_currencies = sorted({cur for c in countries for cur in c["currencies"]})

ALL = ""  # sentinel for "All" so selections survive a language switch
SORTS = {
    "name_az": (lambda c: sort_key(country_name(c)), False),
    "name_za": (lambda c: sort_key(country_name(c)), True),
    "pop_desc": (lambda c: c["population"], True),
    "pop_asc": (lambda c: c["population"], False),
    "area_desc": (lambda c: c["area"], True),
    "area_asc": (lambda c: c["area"], False),
}

# ---- Filters -------------------------------------------------------------
f1, f2, f3, f4, f5 = st.columns([3, 2, 2, 2, 2])
query = f1.text_input(t("search"), placeholder=t("search_ph"), key="f_query")
region = f2.selectbox(
    t("region"), [ALL] + all_regions, key="f_region",
    format_func=lambda r: t("all") if r == ALL else region_label(r),
)
language = f3.selectbox(
    t("language"), [ALL] + all_languages, key="f_language",
    format_func=lambda x: t("all") if x == ALL else x,
)
currency = f4.selectbox(
    t("currency"), [ALL] + all_currencies, key="f_currency",
    format_func=lambda x: t("all") if x == ALL else x,
)
sort_by = f5.selectbox(t("sort_by"), list(SORTS), key="f_sort", format_func=t)
only_favs = st.toggle(t("fav_only"), key="f_favs")

q = sort_key(query.strip())
rows = [
    c
    for c in countries
    if (
        not q
        or q in sort_key(c["name"])
        or q in sort_key(c.get("name_fr", ""))
        or q in sort_key(c["capital"])
        or q == c["code"].lower()
    )
    and (region == ALL or c["region"] == region)
    and (language == ALL or language in c["languages"])
    and (currency == ALL or currency in c["currencies"])
    and (not only_favs or is_favorite(c["code"]))
]

keyfn, reverse = SORTS[sort_by]
rows.sort(key=keyfn, reverse=reverse)

# ---- Pagination ----------------------------------------------------------
pages = max(1, math.ceil(len(rows) / PER_PAGE))
filter_sig = (q, region, language, currency, sort_by, only_favs)
if st.session_state.get("_home_sig") != filter_sig:
    st.session_state["_home_sig"] = filter_sig
    st.session_state["home_page"] = 1
page = min(st.session_state.get("home_page", 1), pages)

st.write(t("n_countries", n=len(rows)))
if not rows:
    st.info(t("no_match"))
    st.stop()

start = (page - 1) * PER_PAGE
visible = rows[start : start + PER_PAGE]

for i in range(0, len(visible), COLS):
    cols = st.columns(COLS)
    for col, c in zip(cols, visible[i : i + COLS]):
        with col, st.container(border=True):
            if c["flag"]:
                st.image(c["flag"], width="stretch")
            st.subheader(country_name(c), anchor=False)
            st.caption(f"{region_label(c['region'])} · {c['capital']}")
            st.write(t("pop_line", n=fmt_int(c["population"])))
            b1, b2 = st.columns(2)
            if b1.button(t("details"), key=f"d_{c['code']}", width="stretch"):
                st.session_state["selected_country"] = c["code"]
                st.switch_page("views/detail.py")
            fav = is_favorite(c["code"])
            if b2.button(
                "Saved" if fav else "Save",
                key=f"f_{c['code']}",
                width="stretch",
                help=t("remove_fav") if fav else t("add_fav"),
            ):
                toggle_favorite(c["code"])
                st.rerun()

if pages > 1:
    p1, p2, p3 = st.columns([1, 2, 1])
    if p1.button(t("prev"), disabled=page <= 1):
        st.session_state["home_page"] = page - 1
        st.rerun()
    p2.markdown(
        f"<div style='text-align:center;padding-top:0.4rem'>{t('page_of', p=page, n=pages)}</div>",
        unsafe_allow_html=True,
    )
    if p3.button(t("next"), disabled=page >= pages):
        st.session_state["home_page"] = page + 1
        st.rerun()
