"""Generate fictional data; no live news or personal information."""
import csv
from pathlib import Path
from datetime import date, timedelta

ROOT = Path(__file__).resolve().parents[1]
TOPICS = [
    ("Politics", "Council announces community planning meeting", "The local council scheduled a public planning meeting."),
    ("Business", "Retailer expands neighborhood delivery service", "A fictional retailer announced a wider delivery area."),
    ("Technology", "Software startup releases accessibility update", "A fictional software team introduced accessibility features."),
    ("Sports", "Cricket tournament opens community registration", "Organizers announced registration for a local cricket tournament."),
    ("Entertainment", "Music festival publishes performance schedule", "Festival organizers published a schedule of performances."),
    ("Health", "Community clinic extends appointment hours", "A fictional clinic announced extended appointment hours."),
    ("Other", "Library opens new reading room", "A community library opened a new reading room."),
]
PLACES = ["Brookfield", "Cedar Valley", "Lakeview", "Riverton", "Maple Grove", "Hillcrest", "Willow Park", "Oak Harbor", "Sunnybank", "Pine Ridge", "Northwood", "Lakeside", "Elm Court", "Meadowbrook", "Fairhaven", "Rosefield", "Westgate", "Stonebridge"]
rows = []
for idx, place in enumerate(PLACES):
    for cat, headline, snippet in TOPICS:
        rows.append({"headline": f"{place}: {headline}", "snippet": snippet[:-1] + f" in {place}.", "source": f"Fictional {place} Bulletin", "date": str(date(2026,12,14)+timedelta(days=idx%4))})
extras = [
    ("You won't believe what this new software app can do!", "A developer announced an app update with few details.", "Fictional Tech Feed", "2026-12-17"),
    ("Shocking cricket twist: click to see what happened next", "A local cricket team announced its match result.", "Fictional Sports Feed", "2026-12-17"),
    ("This changes everything: a retailer's secret they won't tell you", "A shop released a routine delivery announcement.", "Fictional Market Feed", "2026-12-17"),
    ("Satire: Council elects a houseplant as mayor", "A humor publication invented a fictional council story.", "Fictional Satire Desk", "2026-12-17"),
    ("Satire: Robot demands a music festival ticket", "A fictional humor column imagines a robot attending a festival.", "Fictional Satire Desk", "2026-12-17"),
    ("Lakeview library welcomes readers to new room", "A community library opened a new reading room in Lakeview.", "Fictional Community News", "2026-12-16"),
    ("Lakeview library adds a reading space", "A community library opened a new reading room in Lakeview.", "Fictional Community News", "2026-12-16"),
]
for h, s, source, d in extras:
    rows.append(dict(headline=h, snippet=s, source=source, date=d))
rows += [rows[0].copy(), rows[4].copy(), rows[8].copy()]
out = ROOT / "data" / "headlines.csv"
with out.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["headline","snippet","source","date"])
    writer.writeheader()
    writer.writerows(rows)
print(f"Wrote {len(rows)} fictional rows (including 3 duplicate headlines).")
