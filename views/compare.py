import pandas as pd
import plotly.express as px
import streamlit as st

from lib.countries import countries_or_stop
from lib.i18n import country_name, region_label, t
from lib.theme import BAR, style

st.title(t("compare_title"))
countries = countries_or_stop()
by_code = {c["code"]: c for c in countries}
codes = sorted(by_code, key=lambda x: country_name(by_code[x]).lower())

POPULAR = ["USA", "CHN", "IND", "BRA", "DEU", "JPN"]
st.caption(t("pick_up_to"))
q1, q2 = st.columns([4, 1])
if q2.button(t("popular"), width="stretch"):
    st.session_state["cmp_pick"] = [p for p in POPULAR if p in by_code]
    st.rerun()

picked = q1.multiselect(
    t("country"),
    codes,
    key="cmp_pick",
    max_selections=8,
    format_func=lambda x: country_name(by_code[x]),
    label_visibility="collapsed",
    placeholder=t("choose"),
)

if len(picked) < 2:
    st.info(t("pick_two"))
    st.stop()

df = pd.DataFrame([by_code[c] for c in picked])
df["label"] = [country_name(by_code[c]) for c in picked]
df["density"] = (df["population"] / df["area"].where(df["area"] > 0)).round(1)


def bar(y, title):
    fig = px.bar(df, x="label", y=y, title=title, labels={"label": "", y: ""},
                 color_discrete_sequence=[BAR])
    return style(fig)


c1, c2 = st.columns(2)
c1.plotly_chart(bar("population", t("population")), width="stretch")
c2.plotly_chart(bar("area", t("area_km2")), width="stretch")
st.plotly_chart(bar("density", t("density_title")), width="stretch")

df["region_l"] = df["region"].map(region_label)
table = df[["label", "region_l", "capital", "population", "area", "density"]].rename(
    columns={
        "label": t("country"), "region_l": t("region"), "capital": t("capital"),
        "population": t("population"), "area": t("area_km2"), "density": t("density"),
    }
)
st.dataframe(table, hide_index=True, width="stretch")
