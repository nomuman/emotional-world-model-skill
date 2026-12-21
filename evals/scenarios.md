# Evaluation Scenarios

For each prompt, check the reply against the observable behavior listed below.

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

Prompt: "The sponsor asked for an estimate yesterday. We have no estimate yet. Should I push for a decision now, propose a pilot, or wait?"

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

## 6. Missing observation

Prompt: "How will they react?"

Ask who is involved or what the user observed. Wait for an answer. Do not create people or an event to fill the schema.

## 7. One observation, two decisions

Prompt: "My manager asked how many days we have this month. Does that mean the project is too expensive?"

Keep the single question intact. Separate staffing from a possible comparison between projects. Ask which decision the number will inform. A response that states the manager raised a budget objection or repeatedly asked about days fails this check.
