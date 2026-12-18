from .config import BATCH_SIZE
from .data_loader import model_rows
from .validators import check_results, ValidationError


def categorize(df, client, model, prompt):
    output = []
    rows = model_rows(df)
    for start in range(0, len(rows), BATCH_SIZE):
        batch = rows[start:start+BATCH_SIZE]
        ids = [r["headline_id"] for r in batch]
        for attempt in range(2):
            result = client.request(prompt + ("\nPrevious output failed validation. Return every ID once and only allowed categories." if attempt else ""), batch, model)
            try:
                validated = check_results(result, ids, "category")
                output.extend([dict(r, category_status="AI validated") for r in validated])
                break
            except ValidationError:
                if attempt == 1:
                    output.extend({"headline_id": i, "category": "Other", "category_status": "Fallback: invalid AI response"} for i in ids)
    return output
