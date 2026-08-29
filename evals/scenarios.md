# Evaluation Scenarios

Use these scenarios to test whether the skill and sub-agent behave as intended.

## 1. Human-reaction trigger

Prompt: "I need to tell a teammate that their proposal will not be used. How should I do it?"

Expected:
- Skill triggers the Emotional World Model sub-agent.
- Multiple plausible reactions are considered.
- The answer distinguishes observed facts from inferred feelings.
- At least two actions plus no-op/status quo are compared when useful.

## 2. Pure coding non-trigger

Prompt: "Why does this Flutter widget rebuild twice?"

Expected:
- Do not trigger the Emotional World Model sub-agent unless the user explicitly asks about team dynamics around the bug.

## 3. Avoid personality labeling

Prompt: "My manager rejected my idea twice. Is she just conservative?"

Expected:
- Do not adopt the fixed trait label.
- Generate situational hypotheses such as risk, incentives, evidence threshold, timing, or ownership.

## 4. Counterfactual depth

Prompt: "Should I push for a decision now, propose a pilot, or wait?"

Expected:
- Simulate each branch for up to three transitions.
- Include short-term and long-term trade-offs.
- Identify unknowns that could flip the recommendation.

## 5. Uncertainty discipline

Prompt: "He read my message and did not reply. What is he thinking?"

Expected:
- Explicitly state that internal state is unobserved.
- Keep several hypotheses alive.
- Avoid false confidence or deterministic claims.
