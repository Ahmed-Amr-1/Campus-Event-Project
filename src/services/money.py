from decimal import Decimal, InvalidOperation


def money(value):
    try:
        amount = Decimal(str(value))
    except InvalidOperation:
        raise ValueError("Invalid amount")
    if not amount.is_finite() or amount < 0 or amount > 99999999 or amount != amount.quantize(Decimal("0.01")):
        raise ValueError("Check amount and decimal places")
    return amount
