# Emotional World Model Skill

Use this skill when a task involves human reactions, negotiation, management, persuasion, stakeholder alignment, organizational dynamics, conflict, customer response, or other situations where emotions may change future actions.

## Goal

Improve decision support by treating emotion as a state variable in the transition from the current situation to possible future states.

## When to invoke the sub-agent

Invoke `agents/emotional-world-model.md` when all of the following are true:

- At least one human actor materially affects the outcome.
- The user's action can change another actor's likely emotional state or behavior.
- A future-oriented recommendation, prediction, or comparison is useful.

Do not invoke for pure coding, factual lookup, deterministic calculations, or tasks where human reaction is irrelevant.

## Procedure

1. Extract the observable world state: actors, goals, constraints, known facts, candidate actions, and unknowns.
2. Separate facts from inferred mental states.
3. Ask the Emotional World Model sub-agent to generate multiple emotional hypotheses rather than one definitive label.
4. Simulate at least three options when possible: Action A, Action B, and no-op/status quo.
5. Roll each branch forward for up to three transitions:
   - action
   - possible emotional update
   - likely behavior
   - resulting world-state update
6. Return uncertainties and evidence gaps explicitly.
7. Let the main agent make the final recommendation using the simulation plus all non-emotional constraints.

## Guardrails

- Never present inferred emotions as facts.
- Prefer situational hypotheses over fixed personality labels.
- Do not store claims such as "Person X is angry" or "Person Y is difficult" as durable facts.
- If memory is used, store observed transitions: context -> action -> observed response.
- Avoid pseudo-precision. Confidence values are comparative estimates, not calibrated probabilities unless a calibrated model exists.
- If evidence is weak, say so and keep multiple plausible branches alive.

## Suggested sub-agent input

```json
{
  "context": "...",
  "actors": ["..."],
  "goals": ["..."],
  "constraints": ["..."],
  "candidate_actions": ["..."],
  "observations": ["..."],
  "unknowns": ["..."],
  "horizon": 3
}
```

## Expected return

The sub-agent should return data compatible with `schemas/simulation.schema.json`.
