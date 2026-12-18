import pandas as pd
from .config import CATEGORIES


def combine(df, categories, clickbait):
    return df.merge(pd.DataFrame(categories), on="headline_id", validate="one_to_one").merge(pd.DataFrame(clickbait), on="headline_id", validate="one_to_one")


def summarize(df):
    counts = df["category"].value_counts().reindex(CATEGORIES, fill_value=0)
    known = df["is_clickbait"].notna().sum()
    flagged = df["is_clickbait"].eq(True).sum()
    return {"total": len(df), "categories": int((counts > 0).sum()), "clickbait": int(flagged),
            "unknown": int(len(df)-known), "rate": float(100*flagged/known) if known else None}


def filter_rows(df, categories, date, source, query, status):
    mask = df["category"].isin(categories)
    if date != "All dates":
        mask &= df["date"].eq(date)
    if source != "All sources":
        mask &= df["source"].eq(source)
    if query:
        mask &= df["headline"].str.contains(query, case=False, regex=False) | df["snippet"].str.contains(query, case=False, regex=False)
    if status == "Flagged":
        mask &= df["is_clickbait"].eq(True)
    elif status == "Not flagged":
        mask &= df["is_clickbait"].eq(False)
    elif status == "Unknown":
        mask &= df["is_clickbait"].isna()
    return df[mask].copy()
