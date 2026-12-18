from .data_loader import model_rows
from .validators import check_brief, ValidationError


def generate_brief(df, client, model, prompt):
    rows = model_rows(df)
    ids = {r["headline_id"] for r in rows}
    for attempt in range(2):
        output = client.request(prompt + ("\nCorrect any missing IDs, opinions or length errors. Stay below 200 words." if attempt else ""), rows, model)
        try:
            return check_brief(output, ids)
        except ValidationError:
            if attempt:
                raise ValidationError("The generated brief failed validation twice. Try a smaller date selection.")
