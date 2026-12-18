import streamlit as st
import plotly.express as px
from core.analytics import summarize


def metric_cards(df):
    s = summarize(df)
    cards = st.columns(4)
    cards[0].metric("Headlines", s["total"])
    cards[1].metric("Categories", s["categories"])
    cards[2].metric("Clickbait flagged", s["clickbait"])
    cards[3].metric("Flagged rate", f'{s["rate"]:.1f}%' if s["rate"] is not None else "N/A", help="Among headlines with an available assessment.")
    if s["unknown"]:
        st.caption(f'{s["unknown"]} headlines have no clickbait assessment.')


def charts(df):
    cats = df["category"].value_counts().rename_axis("Category").reset_index(name="Headlines")
    a, b = st.columns([3, 2])
    with a:
        fig = px.bar(cats.sort_values("Headlines"), x="Headlines", y="Category", orientation="h",
                     color_discrete_sequence=["#16877A"])
        fig.update_layout(title="Headline categories", margin=dict(l=10,r=10,t=55,b=10), height=315)
        st.plotly_chart(fig, use_container_width=True)
    with b:
        labels = df["is_clickbait"].map({True:"Flagged", False:"Not flagged"}).fillna("Unknown")
        counts = labels.value_counts().rename_axis("Assessment").reset_index(name="Headlines")
        fig = px.pie(counts, names="Assessment", values="Headlines", hole=.65,
                     color="Assessment", color_discrete_map={"Flagged":"#E4A14C","Not flagged":"#16877A","Unknown":"#A3ACB4"})
        fig.update_layout(title="Clickbait assessment", margin=dict(l=10,r=10,t=55,b=10), height=315, legend=dict(orientation="h", y=-.15))
        st.plotly_chart(fig, use_container_width=True)


def details(row):
    st.subheader(row["headline"])
    st.caption(f'{row["headline_id"]} · {row["source"]} · {row["date"]}')
    st.write(row["snippet"])
    st.markdown("**Category**")
    st.write(row["category"])
    st.caption(row["category_status"])
    st.markdown("**Clickbait assessment**")
    flag = row["is_clickbait"]
    if flag is True or str(flag) == "True":
        st.warning("Flagged as possible clickbait")
    elif flag is False or str(flag) == "False":
        st.success("Not flagged as clickbait")
    else:
        st.info("Assessment unavailable")
    st.write(row["reason"])
