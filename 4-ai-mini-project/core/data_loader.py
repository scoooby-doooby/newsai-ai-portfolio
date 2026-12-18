import pandas as pd
from .validators import validate_csv, ValidationError


def load_csv(source):
    try:
        df = pd.read_csv(source, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    except (pd.errors.ParserError, pd.errors.EmptyDataError, UnicodeError, OSError) as exc:
        raise ValidationError("Could not read CSV. Use a non-empty UTF-8 CSV file.") from exc
    df.columns = df.columns.str.strip().str.lower()
    if df.columns.duplicated().any():
        raise ValidationError("Duplicate column names are not allowed.")
    validate_csv(df)
    df = df[["headline", "snippet", "source", "date"]].copy()
    for col in df.columns:
        df[col] = df[col].str.strip()
    df["date"] = pd.to_datetime(df["date"], format="%Y-%m-%d").dt.strftime("%Y-%m-%d")
    normalized = df["headline"].str.casefold().str.replace(r"\s+", " ", regex=True)
    original = len(df)
    df = df.loc[~normalized.duplicated()].reset_index(drop=True)
    df.insert(0, "headline_id", [f"H{i+1:04d}" for i in range(len(df))])
    return df, original - len(df)


def model_rows(df):
    return df[["headline_id", "headline", "snippet"]].to_dict("records")
