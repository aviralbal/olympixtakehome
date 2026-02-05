"""
Rounding Invariant Harness - detects undercharge bugs and overflow issues.

Invariants:
1. Rounding: integer_result >= ceil(precise_result)
2. Overflow: result must fit in safe integer bounds
"""

from decimal import Decimal, ROUND_CEILING
from typing import Optional, Tuple, Dict
import sys

from .amm import calculate_amount_in_buggy, calculate_amount_in_fixed, calculate_precise


MAX_SAFE_INT = 2**256 - 1  
MIN_SAFE_INT = 0


def check_overflow(value: int) -> bool:
    """Check if value would overflow in contract."""
    if value < MIN_SAFE_INT:
        return True
    if value > MAX_SAFE_INT:
        return True
    return False


def check_rounding(amount_out: int, rate: Decimal, use_buggy: bool = True) -> Tuple[int, Decimal, bool, bool]:
    """
    Check if rounding violates safety invariants.
    
    Returns:
        (integer_result, precise_result, rounding_violation, overflow_violation)
    """
    precise = calculate_precise(amount_out, rate)
    safe_minimum = int(precise.to_integral_value(rounding=ROUND_CEILING))
    
    if use_buggy:
        integer_result = calculate_amount_in_buggy(amount_out, rate)
    else:
        integer_result = calculate_amount_in_fixed(amount_out, rate)
    
    # Check both invariants
    rounding_violation = integer_result < safe_minimum
    overflow_violation = check_overflow(integer_result)
    
    return integer_result, precise, rounding_violation, overflow_violation


def find_violation(rate: Decimal, max_amount: int = 100, use_buggy: bool = True) -> Optional[Dict]:
    """Search for rounding or overflow violations."""
    for amount_out in range(1, max_amount + 1):
        integer_result, precise, rounding_violation, overflow_violation = check_rounding(
            amount_out, rate, use_buggy
        )
        
        if rounding_violation or overflow_violation:
            violation_type = []
            if rounding_violation:
                violation_type.append("rounding")
            if overflow_violation:
                violation_type.append("overflow")
                
            return {
                "amount_out": amount_out,
                "charged": integer_result,
                "should_charge": int(precise.to_integral_value(rounding=ROUND_CEILING)),
                "precise": float(precise),
                "undercharge": float(precise - Decimal(integer_result)),
                "violation_type": ", ".join(violation_type)
            }
    
    return None


def check_safe_calculation(amount_out: int, rate: Decimal, use_buggy: bool = True) -> Dict:
    """
    Comprehensive safety check for a calculation.
    
    Returns dict with all safety checks.
    """
    integer_result, precise, rounding_violation, overflow_violation = check_rounding(
        amount_out, rate, use_buggy
    )
    
    return {
        "amount_out": amount_out,
        "result": integer_result,
        "precise": float(precise),
        "rounding_safe": not rounding_violation,
        "overflow_safe": not overflow_violation,
        "all_checks_passed": not (rounding_violation or overflow_violation)
    }
