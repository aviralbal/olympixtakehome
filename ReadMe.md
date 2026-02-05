# Balancer V2 Rounding Exploit - Prevention Tool and PoC

I chose the Balancer V2 exploit from November 2025. Being new to DeFi, I explored multiple incidents like Radiant Capital and Penpie, but this one stuck with me because a small math bug, exploited through a single batched transaction, drained roughly $128M in minutes.

## Why this exploit was interesting

Most hacks I read about were either key compromises, bad access control, or an obvious smart contract logic mistake. Balancer V2 felt interesting and different because the root cause wasn't a missing authorisation or permission check, it was the attacker's idea of packing many micro swaps inside one batchSwap, so that one small bug compounds before anyone could intervene and prevent it. It is that kind of bug that survives audits because an individual operation can look harmless but if done repeated multiple times, becomes catastrophic. What makes it particularly clever is that the exploit didn't require any external manipulation or flash loans, just deep understanding of how tiny rounding errors accumulate when you control the sequence and timing of operations.

## Exploit explanation

When a protocol calculates how much a user must pay, fractional results need rounding. If the precise amount is $1.0001, charge $1.01, not $1.00 and Always round UP so the protocol never undercharges.

Balancer V2 had a path where rounding went the wrong way. Each time, the attacker underpaid by a tiny amount. But they repeated it 65+ times in one batched transaction, causing the cumulative error to become massive.

## What broke

A rounding direction issue in Composable Stable Pool math allowed an attacker to compound tiny errors through batched swaps, suppress pool token pricing, then extract value at an artificially favorable rate.

## My approach to the solution

After reserarching a bit I figured, decimal overflow and rounding errors are among the most common vulnerabilities in blockchain transactions. Despite being simple math bugs in the code, they've caused hundreds of millions of dollars in losses across DeFi protocols. Two major exploits I read on were the Balancer V2 and the BeautyChain exploit (2018) which resulted in a loss of $900 million +. 

These bugs conitnue to pose a threat because a small bug like this is very easily overlooked in audits and traditional testing doesn't affect compounding effects. Most tools look for known exploits and not mathematical properties.


**My approach is simple yet effective**: instead of chasing specific attack patterns, enforce mathematical properties that must always hold true. This catches bugs before they become exploits.

## Proposed prevention tool

An invariant-driven harness that checks financial safety properties for every calculation.

Instead of looking for known exploit signatures, assert properties that must always be true:

**Safety Invariants:**
1. **Rounding**: `contract_amount_in >= ceil(reference_amount_in)` (never undercharge)
2. **Overflow**: `result must fit in uint256 bounds` (prevent overflow exploits)

If either is violated, the protocol has a vulnerability.

### How it works

1. **High precision reference**: Calculate using high precision arithmetic
2. **Differential checker**: Compare contract-style integer math vs reference
3. **Overflow protection**: Check results fit within safe integer bounds (uint256)
4. **Violation detection**: Fail if any safety invariant is violated
5. **Sequence testing**: Test repeated operations to catch compounding bugs

### Why this approach works

This approach is simple to implement and easy to understand and maintain. It catches two major vulnerabilities that caused $100M+ losses. Bugs are caught before deployment and the risk of exploitation almost becomes null. 

### GenAI Analysis Layer

To enhance the solution, I thought of a GenAI analysis layer on top of the system. This system will not be used to find and stop hacks, rather it will be used to assess severity, find the root cause and impact of the cause. It will come with actionable recommendations for updating the system to enhance security and own your code. For this take home, I am not leveraging Open AI's API keys but, I envisioned and coded two modes: 
  - Template-based (works offline, no API key needed)
  - LLM-powered (uses GPT-5 for deeper analysis, requires OpenAI API key)

It will also save detailed analysis to a file for auditing purposes

## Proof of concept

This repo demonstrates the core bug pattern with simple math:

- Rounding functions showing buggy (round down) vs fixed (round up)
- Harness that checks the invariant automatically
- Finds violations in bug mode, none in fixed mode
- Shows how 65 repeated calculations compound into significant losses

## Repo layout

```
poc/
  amm.py        # rounding math (buggy vs fixed)
  harness.py    # invariant checker + overflow protection
  search.py     # compounding simulation
  report.py     # GenAI analysis and reporting
  demo.py       # runnable demo
tests/
  test_harness.py   # 7 tests
```

## How to run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install hypothesis pytest

# Basic demo with the buggy and fixed version
python -m poc.demo --mode bug
python -m poc.demo --mode fixed

# The Gen-AI layer
python -m poc.demo --mode bug --report

# With LLM analysis (requires OPENAI_API_KEY), still in test, didn't have one to test it out completely
export OPENAI_API_KEY="your-key-here"
python -m poc.demo --mode bug --report --llm

# Run tests
pytest -v
```

## Example output

### Basic Demo
```
=== Safety Check Demo (bug mode) ===

Calculation: 10 / 0.997
  Precise result: 10.030090
  Integer result: 10
  Rounding violation: True
  Overflow violation: False

=== Searching for violations ===

VIOLATION FOUND (rounding):
  Amount: 1
  Charged: 1
  Should charge: 2
  Undercharge: 0.003009

=== Compounding over 65 swaps ===

Total undercharge: 6.4544
```

### With AI Report (--report flag)
```
============================================================
SECURITY ANALYSIS REPORT
============================================================

SEVERITY: CRITICAL

FINDINGS:
- Rounding violations: 1
- Overflow violations: 0
- Cumulative undercharge: 6.4544 tokens

ROOT CAUSE:
Integer division truncates fractional results, causing the protocol
to undercharge users. When repeated across multiple operations, this
compounds into significant losses.

POTENTIAL IMPACT:
- Attacker can compound 6.45 token undercharge across 65 swaps
- Similar to Balancer V2 exploit (~$128M drained)
- Each micro-operation loses <0.01 tokens, but compounds exponentially

RECOMMENDED FIX:
1. Change division to round UP for EXACT_OUT swaps:
   - Old: amount_in = numerator / denominator
   - New: amount_in = (numerator + denominator - 1) / denominator

2. Add invariant checks in contract:
   require(amountIn >= preciseCalculation, "Undercharge");

Report saved to: security_report_bug.txt
```


## References

- Balancer exploit post mortem: https://medium.com/balancer-protocol/nov-3-exploit-post-mortem-51dcbeb6b020
- Checkpoint technical breakdown (65+ micro swaps): https://research.checkpoint.com/2025/how-an-attacker-drained-128m-from-balancer-through-rounding-error-exploitation/
- Certora analysis: https://www.certora.com/blog/breaking-down-the-balancer-hack
- Radiant Capital hack: https://www.halborn.com/blog/post/explained-the-radiant-capital-hack-october-2024
- Penpie hack: https://slowmist.medium.com/slowmist-incident-analysis-penpie-hack-e6157975898f
