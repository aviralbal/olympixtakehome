"""
GenAI-powered analysis and reporting layer.

Uses LLM to analyze violations and generate comprehensive security reports.
"""

from typing import List, Dict, Optional
import json


def generate_summary_prompt(violations: List[Dict], test_results: Dict) -> str:
    """Generate prompt for LLM analysis."""
    prompt = f"""You are a smart contract security analyst. Analyze the following test results and violations:

Test Results:
- Total tests run: {test_results.get('total_tests', 0)}
- Rounding violations found: {test_results.get('rounding_violations', 0)}
- Overflow violations found: {test_results.get('overflow_violations', 0)}
- Compounding effect: {test_results.get('total_undercharge', 0)} tokens

Violations Found:
{json.dumps(violations, indent=2)}

Provide a concise security analysis including:
1. Severity assessment (Critical/High/Medium/Low)
2. Root cause explanation
3. Potential impact in production
4. Recommended fix
5. Similar vulnerabilities to watch for

Keep it under 200 words, technical but clear."""
    
    return prompt


def analyze_with_llm(violations: List[Dict], test_results: Dict, api_key: Optional[str] = None) -> str:
    """
    Analyze violations using LLM (OpenAI GPT).
    
    Falls back to template-based report if no API key provided.
    """
    if not api_key:
        return generate_template_report(violations, test_results)
    
    try:
        import openai
        openai.api_key = api_key
        
        prompt = generate_summary_prompt(violations, test_results)
        
        response = openai.ChatCompletion.create(
            model="gpt-5",
            messages=[
                {"role": "system", "content": "You are a smart contract security expert."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=300,
            temperature=0.3
        )
        
        return response.choices[0].message.content
        
    except Exception as e:
        return f"LLM analysis unavailable: {str(e)}\n\n" + generate_template_report(violations, test_results)


def generate_template_report(violations: List[Dict], test_results: Dict) -> str:
    """Generate template-based report (no LLM required)."""
    
    rounding_count = test_results.get('rounding_violations', 0)
    overflow_count = test_results.get('overflow_violations', 0)
    undercharge = test_results.get('total_undercharge', 0)
    
    # Determine severity
    if rounding_count > 0 or overflow_count > 0:
        if undercharge > 1.0 or overflow_count > 0:
            severity = "CRITICAL"
        else:
            severity = "HIGH"
    else:
        severity = "SAFE"
    
    report = f"""
{'='*60}
SECURITY ANALYSIS REPORT
{'='*60}

SEVERITY: {severity}

FINDINGS:
- Rounding violations: {rounding_count}
- Overflow violations: {overflow_count}
- Cumulative undercharge: {undercharge:.4f} tokens

ROOT CAUSE:
"""
    
    if rounding_count > 0:
        report += """Integer division truncates fractional results, causing the protocol
to undercharge users. When repeated across multiple operations, this
compounds into significant losses."""
    
    if overflow_count > 0:
        report += """
Calculations produce values exceeding uint256 bounds (2^256-1).
This can cause silent overflow in contracts, leading to incorrect
token balances or exploitable arithmetic errors."""
    
    if rounding_count == 0 and overflow_count == 0:
        report += """No violations detected. The implementation correctly rounds up
for EXACT_OUT operations and stays within safe integer bounds."""
    
    report += """

POTENTIAL IMPACT:
"""
    
    if rounding_count > 0:
        report += f"""- Attacker can compound {undercharge:.2f} token undercharge across 65 swaps
- Similar to Balancer V2 exploit (~$128M drained)
- Each micro-operation loses <0.01 tokens, but compounds exponentially
"""
    
    if overflow_count > 0:
        report += """- Silent overflow can create tokens out of thin air
- Similar to BeautyChain exploit ($1B+ token supply manipulation)
- Can break core invariants and drain liquidity pools
"""
    
    if rounding_count == 0 and overflow_count == 0:
        report += """- Implementation is safe from rounding and overflow exploits
- Protocol correctly charges users and enforces bounds
"""
    
    report += """
RECOMMENDED FIX:
"""
    
    if rounding_count > 0:
        report += """1. Change division to round UP for EXACT_OUT swaps:
   - Old: amount_in = numerator / denominator
   - New: amount_in = (numerator + denominator - 1) / denominator

2. Add invariant checks in contract:
   require(amountIn >= preciseCalculation, "Undercharge");
"""
    
    if overflow_count > 0:
        report += """3. Use SafeMath or Solidity 0.8+ (built-in overflow protection)
4. Add bounds checks before calculations:
   require(result <= type(uint256).max, "Overflow");
"""
    
    if rounding_count == 0 and overflow_count == 0:
        report += """- No changes needed - implementation is secure
- Continue testing with extreme values
- Monitor for compounding effects in production
"""
    
    report += """
SIMILAR VULNERABILITIES TO WATCH:
- Decimal precision loss in token conversions
- Fee calculations that favor one party
- Unchecked arithmetic in withdrawal/deposit paths
- Price oracle rounding in AMM quotes

{'='*60}
"""
    
    return report


def generate_report(violations: List[Dict], test_results: Dict, use_llm: bool = False, api_key: Optional[str] = None) -> str:
    """
    Generate comprehensive security report.
    
    Args:
        violations: List of detected violations
        test_results: Dictionary with test summary
        use_llm: Whether to use LLM for analysis
        api_key: OpenAI API key (required if use_llm=True)
    """
    if use_llm:
        return analyze_with_llm(violations, test_results, api_key)
    else:
        return generate_template_report(violations, test_results)


def save_report(report: str, filename: str = "security_report.txt"):
    """Save report to file."""
    with open(filename, 'w') as f:
        f.write(report)
    print(f"\nReport saved to: {filename}")
