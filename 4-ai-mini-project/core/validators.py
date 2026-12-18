"""Validate untrusted CSV and structured model responses."""
import re
import pandas as pd
from .config import CATEGORIES, REQUIRED_COLUMNS, MAX_ROWS


class ValidationError(ValueError):
    pass


def validate_csv(df):
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValidationError("Missing required columns: " + ", ".join(missing))
    if df.empty:
        raise ValidationError("No headline rows found.")
    if len(df) > MAX_ROWS:
        raise ValidationError(f"Upload at most {MAX_ROWS} rows at a time.")
    for col in REQUIRED_COLUMNS:
        if df[col].fillna("").astype(str).str.strip().eq("").any():
            raise ValidationError(f"Column '{col}' contains empty values.")
    dates = df["date"].astype(str).str.strip()
    if not dates.str.fullmatch(r"\d{4}-\d{2}-\d{2}").all() or pd.to_datetime(dates, format="%Y-%m-%d", errors="coerce").isna().any():
        raise ValidationError("Dates must be valid YYYY-MM-DD values.")
    for col, limit in (("headline", 350), ("snippet", 1500), ("source", 200)):
        if df[col].astype(str).str.len().gt(limit).any():
            raise ValidationError(f"'{col}' exceeds {limit} characters.")


def check_results(payload, ids, task):
    if not isinstance(payload, dict) or not isinstance(payload.get("results"), list):
        raise ValidationError("Response must have a results list.")
    expected, received = set(ids), {}
    for result in payload["results"]:
        if not isinstance(result, dict):
            raise ValidationError("Every result must be an object.")
        ident = result.get("headline_id")
        if not isinstance(ident, str) or ident not in expected or ident in received:
            raise ValidationError("Unknown, missing, or duplicate headline ID.")
        if task == "category":
            if result.get("category") not in CATEGORIES:
                raise ValidationError("Category not in allowed list.")
            received[ident] = {"headline_id": ident, "category": result["category"]}
        else:
            reason = result.get("reason")
            if type(result.get("is_clickbait")) is not bool or not isinstance(reason, str) or not reason.strip() or len(reason) > 400:
                raise ValidationError("Invalid clickbait flag or reason.")
            received[ident] = {"headline_id": ident, "is_clickbait": result["is_clickbait"], "reason": reason.strip()}
    if set(received) != expected:
        raise ValidationError("Some headline IDs are missing.")
    return [received[i] for i in ids]


OPINION_WORDS = re.compile(r"\b(?:amazing|shocking|outrageous|incredible|obviously|disastrous|brilliant|terrible|unbelievable|miraculous|stunning|must-see)\b", re.I)


def check_brief(payload, ids):
    rows = payload.get("sentences") if isinstance(payload, dict) else None
    if not isinstance(rows, list) or not rows:
        raise ValidationError("Brief must contain sentences.")
    sentences, total = [], 0
    for row in rows:
        if not isinstance(row, dict):
            raise ValidationError("Invalid brief sentence object.")
        sentence, supporting = row.get("sentence"), row.get("headline_ids")
        if not isinstance(sentence, str) or not sentence.strip():
            raise ValidationError("Missing sentence text.")
        if not isinstance(supporting, list) or not supporting or any(not isinstance(i, str) or i not in ids for i in supporting):
            raise ValidationError("Brief has unknown or missing supporting IDs.")
        if OPINION_WORDS.search(sentence):
            raise ValidationError("Brief contains promotional or opinionated wording.")
        total += len(sentence.split())
        sentences.append({"sentence": sentence.strip(), "headline_ids": list(dict.fromkeys(supporting))})
    if total > 200:
        raise ValidationError("Brief exceeds 200 words.")
    return sentences
