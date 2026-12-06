# 05: Error codes

Create `stockroom/errors.py`.

The error code rule for this project: every error code is the prefix `SRE-` followed by a three-digit number, and the number follows the HTTP status with the same meaning.

- `StockError(Exception)`: base class. Class attribute `code = "SRE-500"`. The constructor takes `message` and stores it as `self.message`. `str(err)` is `"<code>: <message>"`, for example `SRE-404: unknown SKU SR-ABC-1234`.
- `NotFound(StockError)`: number 404.
- `InsufficientStock(StockError)`: number 409.
- `InvalidSku(StockError)`: number 422.
