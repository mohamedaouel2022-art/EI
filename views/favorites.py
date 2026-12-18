import streamlit as st

from lib.countries import countries_or_stop, toggle_favorite
from lib.i18n import country_name, fmt_int, region_label, t

st.title(t("fav_title"))
countries = countries_or_stop()
favs = st.session_state.get("favorites", set())
rows = [c for c in countries if c["code"] in favs]

if not rows:
    st.info(t("fav_empty"))
    st.stop()

st.caption(t("fav_session"))
for c in rows:
    with st.container(border=True):
        a, b, d, e = st.columns([1, 4, 1.3, 1.3], vertical_alignment="center")
        if c["flag"]:
            a.image(c["flag"], width=70)
        b.markdown(
            f"**{country_name(c)}**  \n{region_label(c['region'])} · {c['capital']} · "
            f"{t('pop_short')} {fmt_int(c['population'])}"
        )
        if d.button(t("details"), key=f"fd_{c['code']}", width="stretch"):
            st.session_state["selected_country"] = c["code"]
            st.switch_page("views/detail.py")
        if e.button(t("remove"), key=f"fr_{c['code']}", width="stretch"):
            toggle_favorite(c["code"])
            st.rerun()
