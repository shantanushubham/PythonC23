from decimal import Decimal
from secrets import randbelow


MINIMUM_TRANSFER = Decimal("20.00")
CASHBACK_RATE = Decimal("0.05")
MAX_CASHBACK = Decimal("100.00")
MIN_CASHBACK_PAISE = 100


def draw_cashback(transfer_amount: Decimal) -> Decimal | None:
    """Draw a cashback amount from a transfer amount."""

    if transfer_amount < MINIMUM_TRANSFER or randbelow(100) != 0:
        return None

    upper_bound = min(MAX_CASHBACK, transfer_amount * CASHBACK_RATE)
    # Round down to whole paise so the award never exceeds the upper bound.
    max_paise = int(upper_bound * 100)
    paise = MIN_CASHBACK_PAISE + randbelow(max_paise - MIN_CASHBACK_PAISE + 1)
    return Decimal(paise).scaleb(-2)
