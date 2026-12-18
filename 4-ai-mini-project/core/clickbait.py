from .config import BATCH_SIZE
from .data_loader import model_rows
from .validators import check_results, ValidationError


def detect_clickbait(df, client, model, prompt):
    output = []
    rows = model_rows(df)
    for start in range(0, len(rows), BATCH_SIZE):
        batch = rows[start:start+BATCH_SIZE]
        ids = [r["headline_id"] for r in batch]
        for attempt in range(2):
            result = client.request(prompt + ("\nFix invalid structure: every ID once, JSON boolean, nonempty short reason." if attempt else ""), batch, model)
            try:
                output.extend(check_results(result, ids, "clickbait"))
                break
            except ValidationError:
                if attempt == 1:
                    output.extend({"headline_id": i, "is_clickbait": None, "reason": "Unavailable: AI response failed validation twice."} for i in ids)
    return output
