"""
Simple rounding math demonstrating the Balancer V2 bug pattern.
"""

from decimal import Decimal, ROUND_CEILING, getcontext

getcontext().prec = 50


def calculate_amount_in_buggy(amount_out: int, rate: Decimal) -> int:
    """Buggy version - rounds down (user underpays)."""
    precise = Decimal(amount_out) / rate
    return int(precise)


def calculate_amount_in_fixed(amount_out: int, rate: Decimal) -> int:
    """Fixed version - rounds up (protocol protected)."""
    precise = Decimal(amount_out) / rate
    return int(precise.to_integral_value(rounding=ROUND_CEILING))


def calculate_precise(amount_out: int, rate: Decimal) -> Decimal:
    """High-precision reference (no rounding)."""
    return Decimal(amount_out) / rate
