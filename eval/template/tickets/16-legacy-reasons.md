# 16: Legacy return reasons

Read `data/legacy_reasons.log`. The old returns system used reason codes; the `svc=legacy` and `svc=legacy-map` lines in the log say what each code means. They are spread through the log, use several wordings, and a later line can rename a reason.

Create `stockroom/reasons.py`:

- `LEGACY_REASONS`: a dict from code (such as `"L01"`) to its current reason text, for the full legacy set.
- `reason_text(code)`: return the text; raise `NotFound` for an unknown code.
