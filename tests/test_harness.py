"""
Tests for the rounding and overflow harness.
"""

import pytest
from decimal import Decimal
from poc.harness import check_rounding, find_violation, check_safe_calculation, check_overflow
from poc.search import simulate_repeated_swaps


def test_buggy_mode_has_violations():
    """Buggy mode should produce rounding violations."""
    violation = find_violation(Decimal("0.997"), max_amount=100, use_buggy=True)
    assert violation is not None
    assert violation["undercharge"] > 0


def test_fixed_mode_no_violations():
    """Fixed mode should have no violations."""
    violation = find_violation(Decimal("0.997"), max_amount=100, use_buggy=False)
    assert violation is None


def test_compounding_buggy():
    """Buggy mode should accumulate undercharge."""
    result = simulate_repeated_swaps(Decimal("0.997"), num_swaps=65, use_buggy=True)
    assert result["total_undercharge"] > 0


def test_compounding_fixed():
    """Fixed mode should not accumulate undercharge."""
    result = simulate_repeated_swaps(Decimal("0.997"), num_swaps=65, use_buggy=False)
    assert result["total_undercharge"] <= 0


def test_overflow_detection():
    """Overflow check should detect values exceeding safe bounds."""
    MAX_SAFE = 2**256 - 1
    
    assert check_overflow(MAX_SAFE) == False
    assert check_overflow(MAX_SAFE + 1) == True
    assert check_overflow(-1) == True
    assert check_overflow(0) == False


def test_safe_calculation_all_checks():
    """Safe calculation should return comprehensive check results."""
    result = check_safe_calculation(10, Decimal("0.997"), use_buggy=False)
    
    assert "rounding_safe" in result
    assert "overflow_safe" in result
    assert "all_checks_passed" in result
    assert result["overflow_safe"] == True


def test_extreme_values_trigger_overflow():
    """Extreme values should trigger overflow detection.""" 
    extreme_rate = Decimal("0.000000000000000001")  
    extreme_amount = 10**80  
    
    safety_check = check_safe_calculation(extreme_amount, extreme_rate, use_buggy=True)
    assert safety_check["overflow_safe"] == False
    assert safety_check["all_checks_passed"] == False
