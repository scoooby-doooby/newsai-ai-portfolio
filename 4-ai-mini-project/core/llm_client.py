"""Groq only. Never log user content or an API key."""
import json
import time


class LLMError(RuntimeError):
    pass


class LLMClient:
    def __init__(self, key):
        from groq import Groq
        self.client = Groq(api_key=key, max_retries=0, timeout=60.0)

    def request(self, prompt, rows, model):
        from groq import (AuthenticationError, RateLimitError, APIConnectionError,
                          APIStatusError, APITimeoutError)
        for attempt in range(2):
            try:
                result = self.client.chat.completions.create(
                    model=model,
                    messages=[{"role": "system", "content": prompt},
                              {"role": "user", "content": json.dumps({"headlines": rows}, ensure_ascii=False)}],
                    temperature=0, response_format={"type": "json_object"},
                    max_completion_tokens=5000,
                    **({"reasoning_effort": "low"} if model.startswith("openai/gpt-oss") else {}),
                )
                return json.loads(result.choices[0].message.content or "")
            except AuthenticationError:
                raise LLMError("Groq rejected the API key. Check your local secrets.") from None
            except (RateLimitError, APIConnectionError, APITimeoutError) as exc:
                if attempt == 0:
                    time.sleep(2)
                    continue
                raise LLMError("Groq is rate-limited or unreachable. Wait and try again.") from exc
            except APIStatusError as exc:
                if exc.status_code >= 500 and attempt == 0:
                    time.sleep(2)
                    continue
                raise LLMError("Groq could not complete the request. Check the selected model and account limits.") from None
            except (json.JSONDecodeError, TypeError, IndexError):
                return None
