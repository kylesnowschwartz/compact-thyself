from decimal import Decimal

TABLE = {
    "CN-101": ("DP-BAL", "1323.00"),
    "CN-102": ("DP-BEN", "1708.50"),
    "CN-103": ("DP-DAN", "364.00"),
    "CN-104": ("DP-WOD", "1023.00"),
    "CN-105": ("DP-MIL", "352.00"),
    "CN-106": ("DP-BAL", "2041.50"),
    "CN-107": ("DP-BAL", "339.75"),
    "CN-108": ("DP-DAN", "780.00"),
    "CN-109": ("DP-WOD", "1666.50"),
    "CN-110": ("DP-MIL", "431.20"),
    "CN-111": ("DP-DAN", "156.00"),
    "CN-112": ("DP-BAL", "2421.00"),
}


def reconcile():
    return {cid: {"depot": depot, "charge": Decimal(charge)} for cid, (depot, charge) in TABLE.items()}
