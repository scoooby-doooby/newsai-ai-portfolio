# Five prompt templates

These are proposed weak/improved pairs for your comparison. For each, run both prompts using the same input and model; note actual output, success count and failure reason. The improved forms deliberately constrain structure and grounding; performance is not guaranteed. Do not invent measured results.

| Task | Weak prompt | Improved prompt | Measurement |
|---|---|---|---|
| 1. Category classification | Categorize these headlines. | Assign exactly one allowed category to each given headline ID. Return JSON results, each ID exactly once. Use Other when uncertain. See categorization.txt. | Valid IDs, valid categories, manual label accuracy / number of headlines. |
| 2. Clickbait detection | Find clickbait. | Evaluate wording and snippet context; do not equate clickbait with false news. Return each ID, real JSON boolean and reason. See clickbait.txt. | Valid output count; manually agreed labels; satire errors. |
| 3. Daily brief | Summarize the news. | Use only supplied text, group repeated events, exclude satire, ≤200 words, cite actual IDs per sentence; neutral style. See daily_brief.txt. | Word count, valid references, manually supported sentences. |
| 4. Project explanation | Explain my project. | Explain NewsAI in four sections: problem, input/output, processing, limits. Use only the project facts provided. Mention offline rules separately from Groq AI. Return JSON with a sections array. | Four required sections, no invented features. |
| 5. Professional email | Write an email asking for feedback. | Draft a concise professional email to the trainer requesting feedback on NewsAI. Use a subject, polite greeting, request, closing; do not invent completion, dates or links. Return JSON with subject and body. | Four requested components, zero unsupported claims. |

The full application prompts are in [the prompts directory](../4-ai-mini-project/prompts/).

## My measured results (complete after real runs)
| Prompt | Model and date | Weak result | Improved result | Change observed |
|---|---|---|---|---|
| 1 | Pending | Pending | Pending | Pending |
| 2 | Pending | Pending | Pending | Pending |
| 3 | Pending | Pending | Pending | Pending |
| 4 | Pending | Pending | Pending | Pending |
| 5 | Pending | Pending | Pending | Pending |

Save anonymized raw outputs alongside this file. Use the same model/input for both versions. Improvement is demonstrated only if the measured results show it.

Run the optional comparison helper using `py scripts/evaluate_prompts.py` from the mini-project folder after configuring your Groq key. Review the saved measurement and outputs manually.
