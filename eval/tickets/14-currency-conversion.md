# 14: Currency conversion

Read `data/fx_updates.log`. Among the other log lines, it records changes to exchange rates into Australian dollars (AUD) in several wordings, along with previews and corrections. The rate in force for a currency is the result of every real change up to the end of the log. Notes in the log explain how rates are quoted.

Create `stockroom/fx.py`:

- `RATES`: a dict from currency code to a `Decimal` giving AUD for **one** unit of that currency, as in force at the end of the log. Include `"AUD": Decimal("1")`.
- `convert(amount, currency)`: return the AUD amount as a money `Decimal` (use `round_money`). Raise `NotFound` for an unknown currency.
