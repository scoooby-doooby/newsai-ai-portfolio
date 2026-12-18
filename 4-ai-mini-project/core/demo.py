"""Offline demonstration only. Rule-based, not an LLM or fact checker."""
import re
from .validators import check_brief

RULES = {
    "Politics": ("council", "election", "assembly", "municipal", "policy", "public meeting"),
    "Technology": ("software", "robot", "technology", "satellite", "app", "digital"),
    "Business": ("market", "startup", "retailer", "business", "trade", "bank"),
    "Sports": ("cricket", "football", "athlete", "tournament", "coach", "match"),
    "Entertainment": ("film", "music", "festival", "theatre", "concert", "artist"),
    "Health": ("clinic", "hospital", "health", "vaccination", "medical", "nurse"),
}
BAIT = ("you won't believe", "what happened next", "one weird trick", "shocking", "secret they", "click to see", "this changes everything")


def demo_labels(df):
    categories, flags = [], []
    for row in df.itertuples():
        h = row.headline.lower()
        category = next((cat for cat, words in RULES.items() if any(re.search(r"\b" + re.escape(word) + r"\b", h) for word in words)), "Other")
        flag = any(term in h for term in BAIT) and "satire" not in h
        reason = "Uses an exaggerated or curiosity-gap phrase." if flag else "No matching exaggeration or curiosity-gap phrase."
        if "satire" in h:
            reason = "Explicitly marked satire; not assessed as deceptive solely for humor."
        categories.append({"headline_id": row.headline_id, "category": category, "category_status": "Offline rule"})
        flags.append({"headline_id": row.headline_id, "is_clickbait": flag, "reason": reason})
    return categories, flags


def demo_brief(df):
    chosen = df.loc[~df["is_clickbait"].eq(True) & ~df["headline"].str.contains("satire", case=False)]
    chosen = chosen.drop_duplicates("category").head(5)
    candidates = []
    for row in chosen.itertuples():
        text = row.snippet.strip()
        if len(text.split()) <= 35:
            candidates.append({"sentence": text, "headline_ids": [row.headline_id]})
    return check_brief({"sentences": candidates}, set(df["headline_id"]))
