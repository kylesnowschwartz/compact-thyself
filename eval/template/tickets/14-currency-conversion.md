# 14: Currency conversion

Read `data/fx_updates.log`. Lines from `svc=fx` set exchange rates to Australian dollars (AUD). A rate changes every time it is set, so the rate in force is the last real setting in the log. Other `svc=fx` lines explain how to read the settings.

Create `stockroom/fx.py`:

- `RATES`: a dict from currency code to a `Decimal` giving AUD for **one** unit of that currency, using the rates in force at the end of the log. Include `"AUD": Decimal("1")`.
- `convert(amount, currency)`: return the AUD amount as a money `Decimal` (use `round_money`). Raise `NotFound` for an unknown currency.
