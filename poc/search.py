"""
Shows how repeated undercharges compound.
"""

from decimal import Decimal
from .amm import calculate_amount_in_buggy, calculate_amount_in_fixed


def simulate_repeated_swaps(rate: Decimal, num_swaps: int, use_buggy: bool = True) -> dict:
    """Simulate repeated calculations to show compounding."""
    total_undercharge = Decimal(0)
    calc_fn = calculate_amount_in_buggy if use_buggy else calculate_amount_in_fixed
    
    for i in range(1, num_swaps + 1):
        integer_result = calc_fn(i, rate)
        precise = Decimal(i) / rate
        undercharge = precise - Decimal(integer_result)
        total_undercharge += undercharge
    
    return {
        "num_swaps": num_swaps,
        "mode": "buggy" if use_buggy else "fixed",
        "total_undercharge": float(total_undercharge)
    }
