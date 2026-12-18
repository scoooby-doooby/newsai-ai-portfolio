# AI-assisted coding evidence

The mini-project implementation is in [4-ai-mini-project](../4-ai-mini-project/).

## Observed bug and fix (actual development test)
The original offline category rule searched for raw substrings. It interpreted the token "app" inside "happened" as Technology and inside "appointment" as Technology. A cricket clickbait filter test failed, and the sample contained only six represented categories instead of seven.

**Before:**
```python
any(word in h for word in words)
```

**After:**
```python
any(re.search(r"\b" + re.escape(word) + r"\b", h) for word in words)
```

This uses word boundaries to prevent accidental substring matches. The rule order was also adjusted to give software/technology terms precedence over the broader business keyword "startup".

The actual failure log and the retest are in the mini-project evidence folder. These are AI-assisted development findings, not a claim that the student personally identified them. Reproduce the tests yourself and add your own explanation of what you learned.
