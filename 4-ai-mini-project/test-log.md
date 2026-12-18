# Test log and improvement evidence

## Actual local automated tests
See the full initial and final logs in [evidence](evidence/). Tests use synthetic input and fake clients; the real Groq API is not tested without a key. The Streamlit smoke test checks the four offline pages, search and brief generation.

**Observed failure:** the offline category rule matched the substring "app" in unrelated words ("happened", "appointment"). This resulted in two failed regression checks.  
**Change:** use regex word boundaries for category keywords. Also prioritize software terms over generic business terms.  
**Retest:** see final automated test results for actual status. This is a code/rule improvement, not a measured live LLM prompt improvement.

## Required live prompt improvement (student to complete)
1. Choose a small CSV and use the same Groq model for the weak and improved prompts.
2. Weak: "Categorize these headlines." Compare to the structured prompt in prompts/categorization.txt.
3. Record exact accepted labels, valid IDs, schema failures and manually agreed classifications.
4. If improvement fails, record that honestly.

| Test input | Weak prompt passes / total | Improved prompt passes / total | Failure observations |
|---|---|---|---|
| Small sample | Pending live run | Pending live run | Pending |
| Satire / repeated event | Pending live run | Pending live run | Pending |

## Manual demo checklist
- [ ] Valid real input CSV, correct validation and preview.
- [ ] Groq produces labels and reasons for every ID.
- [ ] Check ambiguous topics and satire manually.
- [ ] Daily brief refers to actual supplied headlines; verify each sentence.
- [ ] Observe/record any API or schema errors.
- [ ] Capture screenshots with no secrets visible.
