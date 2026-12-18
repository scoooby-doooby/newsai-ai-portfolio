"""NewsAI — Streamlit dashboard. Run from this folder: streamlit run app.py."""
import uuid
from io import BytesIO
import pandas as pd
import streamlit as st
from core.config import ROOT, CATEGORIES, LABEL_MODEL, BRIEF_MODEL, PROMPT_DIR, get_api_key
from core.data_loader import load_csv
from core.validators import ValidationError
from core.llm_client import LLMClient, LLMError
from core.categorizer import categorize
from core.clickbait import detect_clickbait
from core.brief import generate_brief
from core.analytics import combine, filter_rows
from core.demo import demo_labels, demo_brief
from ui.styles import apply_styles
from ui.components import metric_cards, charts, details

st.set_page_config(page_title="NewsAI | Headline intelligence", page_icon="📰", layout="wide")
apply_styles()

CAT_PROMPT = (PROMPT_DIR / "categorization.txt").read_text(encoding="utf-8")
CLICK_PROMPT = (PROMPT_DIR / "clickbait.txt").read_text(encoding="utf-8")
BRIEF_PROMPT = (PROMPT_DIR / "daily_brief.txt").read_text(encoding="utf-8")


@st.cache_data(ttl=3600, max_entries=30, show_spinner=False)
def analyze(df, mode, label_model, cat_prompt, click_prompt, session_scope, _api_key):
    if mode == "Groq AI":
        client = LLMClient(_api_key)
        cats = categorize(df, client, label_model, cat_prompt)
        flags = detect_clickbait(df, client, label_model, click_prompt)
    else:
        cats, flags = demo_labels(df)
    return combine(df, cats, flags)


@st.cache_data(ttl=3600, max_entries=30, show_spinner=False)
def make_brief(df, mode, model, prompt, session_scope, _api_key):
    if mode == "Groq AI":
        return generate_brief(df, LLMClient(_api_key), model, prompt)
    return demo_brief(df)


def load_sample():
    df, removed = load_csv(ROOT / "data" / "headlines.csv")
    st.session_state.update(df=df, removed=removed, data_name="Fictional sample data",
                            result=None, brief=None, revision=uuid.uuid4().hex)


def install_input(df, removed, name):
    st.session_state.update(df=df, removed=removed, data_name=name,
                            result=None, brief=None, revision=uuid.uuid4().hex)


def csv_export(df):
    safe = df.copy()
    for col in safe.select_dtypes(include=["object", "string"]).columns:
        safe[col] = safe[col].map(lambda v: "'" + v if isinstance(v,str) and v.lstrip().startswith(("=", "+", "-", "@")) else v)
    return safe.to_csv(index=False).encode("utf-8")


if "session_scope" not in st.session_state:
    st.session_state.session_scope = uuid.uuid4().hex
if "df" not in st.session_state:
    load_sample()
    st.session_state.result = analyze(st.session_state.df, "Offline demo", LABEL_MODEL, CAT_PROMPT, CLICK_PROMPT, st.session_state.session_scope, "")
    st.session_state.result_mode = "Offline demo"

with st.sidebar:
    st.title("📰 NewsAI")
    st.caption("Headline categorizer & daily brief")
    page = st.radio("Navigation", ["Upload & Data", "Dashboard", "Daily Brief", "Headline Details"], label_visibility="collapsed")
    st.divider()
    mode = st.radio("Analysis engine", ["Offline demo", "Groq AI"], help="Offline mode uses rules. Groq mode calls the external AI API.")
    key = get_api_key()
    if mode == "Groq AI":
        st.caption(f"Label model: {LABEL_MODEL}")
        if key:
            st.success("API key configured")
        else:
            st.warning("Groq API key not configured. See README setup.")
    else:
        st.info("Offline demonstration; no API calls.")
    st.divider()
    st.caption("Data: " + st.session_state.data_name)
    st.caption("Clickbait labels are estimates, not fact checks.")

df = st.session_state.df
result = st.session_state.result
rev = st.session_state.revision

if page == "Upload & Data":
    st.title("NewsAI")
    st.markdown("Explore headline topics, assess sensational wording and create a source-linked daily brief.")
    st.subheader("1. Choose headline data")
    c1, c2 = st.columns([3, 2])
    with c1:
        uploaded = st.file_uploader("Upload a CSV", type=["csv"], help="Required columns: headline, snippet, source, date (YYYY-MM-DD). Up to 500 rows.")
        if uploaded is not None and st.button("Validate & load CSV", type="secondary"):
            try:
                new_df, removed = load_csv(BytesIO(uploaded.getvalue()))
                install_input(new_df, removed, uploaded.name)
                st.rerun()
            except ValidationError as exc:
                st.error(str(exc))
    with c2:
        st.write("Try a fictional dataset with multiple topics, clickbait examples, satire and duplicates.")
        if st.button("Load sample dataset"):
            load_sample()
            st.rerun()
        st.download_button("Download sample CSV", (ROOT / "data/headlines.csv").read_bytes(), "headlines.csv", "text/csv")
    st.success(f"{len(df)} unique headlines loaded; {st.session_state.removed} duplicate rows removed.")
    st.dataframe(df.head(12), hide_index=True, use_container_width=True)
    st.subheader("2. Analyze headlines")
    ready = mode == "Offline demo" or bool(key)
    consent = True
    if mode == "Groq AI":
        st.warning("Groq receives headline IDs, headline text and snippets. Do not upload sensitive or personal information. API usage is subject to provider limits or charges.")
        consent = st.checkbox("I understand and want to send this data to Groq.", key="consent_" + rev)
    if st.button(f"Run {mode} analysis", type="primary", disabled=not ready or not consent):
        try:
            with st.spinner("Analyzing headlines…"):
                result = analyze(df, mode, LABEL_MODEL, CAT_PROMPT, CLICK_PROMPT, st.session_state.session_scope, key)
            st.session_state.result = result
            st.session_state.result_mode = mode
            st.session_state.brief = None
            st.success("Analysis complete. Open Dashboard in the sidebar.")
        except (LLMError, ValidationError) as exc:
            st.error(str(exc))
        except Exception:
            st.error("Analysis could not finish. Check your setup and try again.")
    if st.session_state.result is not None:
        st.caption("Available result: " + st.session_state.result_mode)

elif result is None:
    st.title(page)
    st.info("Load a dataset and run analysis on the Upload & Data page first.")

else:
    st.caption(f"Analysis: {st.session_state.result_mode}  ·  {st.session_state.data_name}")
    if st.session_state.result_mode != mode:
        st.info("The displayed result uses the previously selected engine. Re-run analysis to switch engines.")
    fallback = result["category_status"].str.startswith("Fallback").sum()
    if fallback:
        st.warning(f"{fallback} category labels use Other because the model returned invalid results. Review before use.")
    if page == "Dashboard":
        st.title("Headline dashboard")
        st.write("Filter the analyzed dataset. Metrics and charts update without another AI call.")
        with st.expander("Filters & search", expanded=True):
            cats = st.multiselect("Categories", CATEGORIES, default=list(CATEGORIES), key="cats_"+rev)
            c1,c2,c3 = st.columns(3)
            date = c1.selectbox("Date", ["All dates"] + sorted(result["date"].unique().tolist(), reverse=True), key="date_"+rev)
            source = c2.selectbox("Source", ["All sources"] + sorted(result["source"].unique().tolist()), key="source_"+rev)
            status = c3.selectbox("Clickbait", ["All", "Flagged", "Not flagged", "Unknown"], key="status_"+rev)
            q = st.text_input("Search headline or snippet", placeholder="e.g. cricket", key="search_"+rev)
        filtered = filter_rows(result,cats,date,source,q,status)
        metric_cards(filtered)
        if filtered.empty:
            st.info("No matching headlines. Adjust your filters.")
        else:
            charts(filtered)
            st.subheader("Headline results")
            st.dataframe(filtered[["headline_id","headline","category","is_clickbait","reason","source","date","category_status"]], hide_index=True, use_container_width=True)
            st.download_button("Export filtered results", csv_export(filtered), "newsai_results.csv", "text/csv")

    elif page == "Daily Brief":
        st.title("Daily brief")
        st.write("Generate a short overview with supporting headline IDs. Review sources for factual accuracy.")
        day = st.selectbox("Select date", sorted(result["date"].unique().tolist(), reverse=True), key="briefdate_"+rev)
        daily = result[result["date"].eq(day)].copy()
        active_mode = st.session_state.result_mode
        st.caption(f"{len(daily)} headlines on {day}")
        consent = True
        if active_mode == "Groq AI":
            consent = st.checkbox("Send the selected day's headlines and snippets to Groq.", key="briefconsent_"+rev)
        if st.button("Generate daily brief", type="primary", disabled=(active_mode=="Groq AI" and (not key or not consent))):
            try:
                with st.spinner("Creating the daily brief…"):
                    sentences = make_brief(daily, active_mode, BRIEF_MODEL, BRIEF_PROMPT, st.session_state.session_scope, key)
                st.session_state.brief = (day, active_mode, sentences)
            except (ValidationError, LLMError) as exc:
                st.error(str(exc))
            except Exception:
                st.error("Brief could not be generated. Check your setup.")
        saved = st.session_state.brief
        if saved and saved[:2] == (day,active_mode):
            sentences = saved[2]
            st.subheader("Brief for " + day)
            st.caption(f"{sum(len(s['sentence'].split()) for s in sentences)} words · {active_mode}")
            available = daily.set_index("headline_id")
            for item in sentences:
                st.write(item["sentence"])
                with st.expander("Supporting headlines: " + ", ".join(item["headline_ids"])):
                    for ident in item["headline_ids"]:
                        row = available.loc[ident]
                        st.text(row["headline"])
                        st.caption(row["source"])
                        st.text(row["snippet"])
            st.download_button("Download brief", "\n\n".join(s["sentence"]+" ["+", ".join(s["headline_ids"])+"]" for s in sentences), "daily_brief.txt", "text/plain")
            st.caption("Valid IDs and a word-limit check do not guarantee factual accuracy. This is a synthesis of supplied data only.")
    else:
        st.title("Headline details")
        lookup = result.set_index("headline_id", drop=False)
        ident = st.selectbox("Choose headline", lookup.index.tolist(), format_func=lambda i: i+" · "+lookup.loc[i,"headline"], key="detail_"+rev)
        details(lookup.loc[ident])
