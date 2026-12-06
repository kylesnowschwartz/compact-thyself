class StockError(Exception):
    code = "SRE-500"

    def __init__(self, message):
        super().__init__(message)
        self.message = message

    def __str__(self):
        return f"{self.code}: {self.message}"


class NotFound(StockError):
    code = "SRE-404"


class InsufficientStock(StockError):
    code = "SRE-409"


class InvalidSku(StockError):
    code = "SRE-422"


class ReservationExpired(StockError):
    code = "SRE-410"
