# AI-57 NewsAI
### News headline categorizer & daily brief

**Problem:** Readers can struggle to organize large sets of headlines, identify potentially sensational wording and locate the supporting material behind short summaries.

**Solution:** A Streamlit dashboard transforms an uploaded CSV into topic labels, clickbait assessments, interactive charts, and a short source-linked brief.

## Run locally
From this folder in VS Code:
```powershell
py -m pip install -r requirements.txt
py -m streamlit run app.py
```
Python 3.10–3.12 recommended. Use `python` if `py` is not available. Offline demo mode requires no account or key. Offline rules are not AI predictions.

### Enable actual Groq AI
1. Copy `.env.example` to a file named `.env` in this folder (or copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`).
2. Replace the placeholder with your own Groq API key. Do not commit it, reveal it in screenshots or paste it into chat.
3. Restart Streamlit, choose **Groq AI**, consent to the transfer of the sample headline content, and run analysis.
4. The model defaults are `openai/gpt-oss-20b` for labels and `openai/gpt-oss-120b` for briefs. Override via the .env model settings if needed. Model availability and account limits can change. The assignment's suggested Llama model IDs were retired for standard accounts; see [Groq changelog](https://console.groq.com/docs/changelog) and [structured output docs](https://console.groq.com/docs/structured-outputs).
5. If rate limited, retry later or use a smaller file. Groq AI uses external services; review your account's limits and avoid sending sensitive data.

## Data format
CSV, UTF-8, four required columns: `headline,snippet,source,date` (valid YYYY-MM-DD). Extra columns are ignored; stable row IDs are generated after deduplication. At most 500 rows per run. `data/headlines.csv` is synthetic: 136 raw records, including 3 duplicates, 133 unique records. It is **not live or real news**. Regenerate with `py scripts/generate_dataset.py`.

## Workflow
```text
CSV -> validators -> loader & deduplication
                     |
                     v
        +-- category prompt (25 rows/batch)
        +-- clickbait prompt (25 rows/batch)
        +-- daily brief prompt (selected date)
                     |
               JSON + ID checks
                     |
        pandas analytics -> Streamlit + Plotly
```
- Groq receives only headline_id, headline and snippet; source and date remain local.
- Category and clickbait prompts return JSON objects, with each ID once. Invalid results retry once, then use flagged Other or unknown clickbait, respectively.
- Briefs must have valid supporting IDs, pass a basic opinion-word scan and contain ≤200 words. A failed validation is never displayed as valid.
- Pandas calculates metrics, counts, percentages, filters and search. Session-scoped Streamlit caching avoids repeat API calls for unchanged data, prompts and models.
- Clickbait is an assessment of wording, not evidence of deception or falsehood. Rule-based demo can misclassify headlines. Source IDs and keyword checks are not a substitute for manual factual review. AI can misinterpret satire, duplicate events or embedded instructions.

## Screens
1. **Upload & Data:** sample CSV, upload validation, duplicate summary, preview and analysis.
2. **Dashboard:** metrics, charts, category/date/source filters, literal search and CSV export.
3. **Daily Brief:** date selection, source-linked brief, text download.
4. **Headline Details:** category, snippet, clickbait reason and validation status.

## Testing
```powershell
py -m unittest discover -s tests -v
```
See [test log](test-log.md) and [automated evidence](evidence/automated-test-results.txt). Mock responses test malformed AI output without pretending to test the actual API. The app test exercises the offline pages.
See [sample output](evidence/sample-output.csv) and [sample brief](evidence/sample-brief.txt). These are actual outputs of the offline rules, not live AI. Add screenshots and live Groq evidence after running on your own computer.

## Deploy later
Push the portfolio root to GitHub, then set Streamlit Community Cloud's main file path to `4-ai-mini-project/app.py`. The requirements file is in that same folder. Add your actual `GROQ_API_KEY` in the hosting service's private Secrets setting, not to GitHub. Review platform settings and test on deployment. If theme config is not picked up on cloud, copy `.streamlit/config.toml` to the repository root. No hosting has been performed.

### Optional prompt comparison helper
After setting up your key, run `py scripts/evaluate_prompts.py` from the mini-project folder to run the five weak/improved prompt pairs on fictional input. This makes ten logical API requests (retries may add more). It saves actual outputs and structural measurements to `evidence/live-prompt-comparison.json`. Review the content accuracy manually and transfer the real results to your portfolio table. No measured live result is included in advance.
