# 16: Legacy return reasons

Read `data/legacy_reasons.log`. The old returns system used reason codes, and lines in this log say what each code means, in several wordings. A later line can change a reason's text, and some lines mention texts that were never adopted or codes that are not ours.

Create `stockroom/reasons.py`:

- `LEGACY_REASONS`: a dict from code (such as `"L01"`) to its current reason text, for the full set of codes that were issued.
- `reason_text(code)`: return the text; raise `NotFound` for any other code.
