---
name: emotional-world-model-skill
description: "Compare possible responses to a proposal, negotiation or workplace decision. Use when the next step depends on another person’s reaction and the available evidence is incomplete."
---

# Emotional World Model Skill

A manager asks how many days the team can spend on a proposal. A staffing limit and a comparison with a competing project would call for different estimates. Identify the evidence for each interpretation and what would change the next move.

## When to invoke the sub-agent

Invoke `agents/emotional-world-model.md` when all of the following are true:

- At least one human actor materially affects the outcome.
- The user's action can change another actor's likely emotional state or behavior.
- A future-oriented recommendation, prediction, or comparison is useful.

Do not invoke for pure coding, factual lookup, deterministic calculations, or tasks where human reaction is irrelevant.

## Compare the choices

1. List roles, constraints and observations. Preserve the wording and frequency of the original event. If a role or observation is missing, ask one question that could change the advice and wait for evidence.
2. Where the facts support more than one explanation, identify what would distinguish them. A staffing question could be about free days or project priority. Avoid fixed personality labels.
3. Compare the proposed action with a real alternative and the cost of waiting. Trace up to three steps per choice. For each step, connect a possible interpretation to an observable response and a consequence for the decision.
4. Combine the comparison with costs, timing and technical constraints. The main agent recommends the next move. Include one question the user could ask and how different answers would change that move. If no separate agent is available, perform the comparison directly and say so.

Treat `confidence` as a rough comparison. Avoid probability claims. In authorized notes, keep the situation, the action taken and the observed response. Keep inferred feelings out of the factual record.

## Reply to the user

Start with a sentence they could use in the conversation. Give the decision that would change with each plausible answer. If they want a comparison, state each option's tradeoff once. Keep the simulation JSON and confidence scores out of the reply unless requested.

> “What will you decide once you know the number of days?” If the manager needs available capacity, bring this month's team calendar. If they are choosing between projects, estimate each one against the same scope.

## Test the first fork

Compare two paths side by side. Ignore guessed feelings for a moment. At the first different reply or practical consequence, ask what could be checked **before** committing. If the same reply leads to different consequences, name the missing condition. If neither differs, do not choose on the basis of inferred mood. A reply outside both predictions reopens the question.

With Python 3.11 and `jsonschema==4.26.0` installed in the active environment, the optional offline helper `python3 scripts/check_output.py input.json --fork 0 1` locates the first textual difference in behavior or consequences. Check that the meaning actually differs. Align step lengths and time units first. For three or more options, try `--observe` to find the shared step with the smallest largest group of identical predicted replies. Ask which distinction matters before acting.

## Suggested sub-agent input

```json
{
  "context": "A proposal for the next planning meeting",
  "actors": [
    "Manager reviewing the proposal"
  ],
  "goals": [
    "Find out what the decision requires"
  ],
  "constraints": [
    "There is no estimate yet."
  ],
  "candidate_actions": [
    "Ask for full approval",
    "Propose a one-day trial",
    "Wait a week"
  ],
  "observations": [
    "The manager asked how many development days remain this month."
  ],
  "unknowns": [
    "Which decision depends on the estimate?"
  ],
  "horizon": 1
}
```

Give each action at least one short-term effect, long-term effect or concrete risk in `tradeoffs`. Follow the [output schema](schemas/simulation.schema.json). See the [worked example in Japanese](examples/proposal.json).
