"""
Demo: Rounding bug detection, overflow checks, and compounding effect.
"""

import argparse
import os
from decimal import Decimal
from .harness import check_rounding, find_violation, check_safe_calculation
from .search import simulate_repeated_swaps
from .report import generate_report, save_report


def main():
    parser = argparse.ArgumentParser(description="Rounding exploit PoC")
    parser.add_argument("--mode", choices=["bug", "fixed"], default="bug")
    parser.add_argument("--report", action="store_true", help="Generate AI analysis report")
    parser.add_argument("--llm", action="store_true", help="Use LLM for report (requires OPENAI_API_KEY)")
    args = parser.parse_args()
    
    use_buggy = (args.mode == "bug")
    rate = Decimal("0.997")
    
    print(f"\n=== Safety Check Demo ({args.mode} mode) ===\n")
    
    amount_out = 10
    integer_result, precise, rounding_violation, overflow_violation = check_rounding(
        amount_out, rate, use_buggy
    )
    
    print(f"Calculation: {amount_out} / {rate}")
    print(f"  Precise result: {precise:.6f}")
    print(f"  Integer result: {integer_result}")
    print(f"  Rounding violation: {rounding_violation}")
    print(f"  Overflow violation: {overflow_violation}")
    
    print(f"\n=== Searching for violations ===\n")
    violation = find_violation(rate, max_amount=100, use_buggy=use_buggy)
    
    if violation:
        print(f"VIOLATION FOUND ({violation['violation_type']}):")
        print(f"  Amount: {violation['amount_out']}")
        print(f"  Charged: {violation['charged']}")
        print(f"  Should charge: {violation['should_charge']}")
        print(f"  Undercharge: {violation['undercharge']:.6f}")
    else:
        print("No violations found - all safety checks passed.")
    
    print(f"\n=== Compounding over 65 swaps ===\n")
    result = simulate_repeated_swaps(rate, num_swaps=65, use_buggy=use_buggy)
    print(f"Total undercharge: {result['total_undercharge']:.4f}")
    
    print(f"\n=== Overflow Protection Demo ===\n")
    extreme_rate = Decimal("0.0000000001")
    extreme_amount = 10**50
    
    safety_check = check_safe_calculation(extreme_amount, extreme_rate, use_buggy)
    print(f"Extreme calculation: {extreme_amount} / {extreme_rate}")
    print(f"  Rounding safe: {safety_check['rounding_safe']}")
    print(f"  Overflow safe: {safety_check['overflow_safe']}")
    print(f"  All checks passed: {safety_check['all_checks_passed']}")
    
    if use_buggy:
        print("\n---")
        print("In the real Balancer exploit, the rounding compounding")
        print("across 65+ swaps drained ~$128M.")
        print("The harness would have caught this before deployment.")
    
    # Generate AI-powered report if requested
    if args.report:
        print("\n" + "="*60)
        print("GENERATING SECURITY ANALYSIS REPORT...")
        print("="*60)
        
        violations = []
        if violation:
            violations.append(violation)
        
        test_results = {
            'total_tests': 1,
            'rounding_violations': 1 if (violation and 'rounding' in violation.get('violation_type', '')) else 0,
            'overflow_violations': 1 if (violation and 'overflow' in violation.get('violation_type', '')) else 0,
            'total_undercharge': result['total_undercharge']
        }
        
        api_key = os.environ.get('OPENAI_API_KEY') if args.llm else None
        report = generate_report(violations, test_results, use_llm=args.llm, api_key=api_key)
        
        print(report)
        
        save_report(report, f"security_report_{args.mode}.txt")


if __name__ == "__main__":
    main()
