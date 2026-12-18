"""Optional real Groq prompt comparison. Uses fictional sample input only."""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.config import ROOT, LABEL_MODEL, PROMPT_DIR, get_api_key
from core.data_loader import load_csv, model_rows
from core.llm_client import LLMClient, LLMError
from core.validators import check_results, check_brief, ValidationError


def compare(task, response, ids):
    try:
        if task == "category":
            return f"Schema accepted: {len(check_results(response, ids, 'category'))}/{len(ids)} records"
        if task == "clickbait":
            return f"Schema accepted: {len(check_results(response, ids, 'clickbait'))}/{len(ids)} records"
        if task == "brief":
            rows = check_brief(response, set(ids))
            return f"Schema accepted: {len(rows)} source-linked sentences, {sum(len(r['sentence'].split()) for r in rows)} words"
        if task == "explanation":
            sections = response.get("sections", []) if isinstance(response, dict) else []
            expected = {"problem", "input/output", "processing", "limits"}
            names = {str(s.get("heading", "")).strip().lower() for s in sections if isinstance(s, dict) and isinstance(s.get("text"), str) and s["text"].strip()} if isinstance(sections,list) else set()
            return f"Expected sections: {len(expected & names)}/4"
        if task == "email":
            subject = response.get("subject") if isinstance(response,dict) else None
            body = response.get("body") if isinstance(response,dict) else None
            return f"Nonempty JSON fields: {sum(isinstance(x,str) and bool(x.strip()) for x in (subject,body))}/2; review four email components manually."
    except ValidationError as exc:
        return f"Schema rejected: {exc}"
    return "Schema rejected"


def main():
    key = get_api_key()
    if not key:
        print("Configure your own GROQ_API_KEY in .env first.")
        return
    client = LLMClient(key)
    df,_ = load_csv(ROOT/"tests/edge_cases.csv")
    rows = model_rows(df)
    ids = [row["headline_id"] for row in rows]
    facts = [{"headline_id":"P1","headline":"NewsAI project facts","snippet":"CSV input; category and clickbait labels; source-linked short brief; Pandas and Plotly dashboard; offline rule mode and optional Groq AI. Live testing and deployment status are not established."}]
    cases = [
        ("category", "Categorize these headlines. Return JSON.", (PROMPT_DIR/"categorization.txt").read_text(), rows),
        ("clickbait", "Find clickbait. Return JSON.", (PROMPT_DIR/"clickbait.txt").read_text(), rows),
        ("brief", "Summarize the news. Return JSON.", (PROMPT_DIR/"daily_brief.txt").read_text(), rows),
        ("explanation", "Explain my project. Return JSON.", 'Use only the supplied facts. Return JSON {"sections":[{"heading":"Problem","text":"..."},{"heading":"Input/Output","text":"..."},{"heading":"Processing","text":"..."},{"heading":"Limits","text":"..."}]}. Separate offline rules from Groq AI. Do not invent features.', facts),
        ("email", "Write an email asking for feedback. Return JSON.", 'Draft a short professional email to the trainer requesting feedback on NewsAI. Include subject, greeting, request and sign-off. Do not invent completion or deployment. Return JSON {"subject":"...","body":"..."} only.', facts),
    ]
    report = {"model":LABEL_MODEL,"date":datetime.now(timezone.utc).isoformat(),"note":"Structural measurements only; manually judge classification, grounding and factual claims.","cases":[]}
    for task,weak,improved,inputs in cases:
        case = {"task":task,"input":inputs}
        for label,prompt in (("weak",weak),("improved",improved)):
            try:
                response = client.request(prompt,inputs,LABEL_MODEL)
                case[label] = {"prompt":prompt,"output":response,"measurement":compare(task,response,ids)}
            except LLMError as exc:
                case[label] = {"prompt":prompt,"error":str(exc),"measurement":"Not measured (API failure)"}
            print(task,label,case[label]["measurement"])
        report["cases"].append(case)
    path = ROOT/"evidence/live-prompt-comparison.json"
    path.write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
    print("Saved", path)


if __name__ == "__main__":
    main()
