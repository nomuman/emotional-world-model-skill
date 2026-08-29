# emotional-world-model-skill

A small experimental agent skill inspired by the **Large Emotional World Model (LEWM)** idea: when humans influence the future, treat emotional state as an uncertain state variable rather than ignoring it or turning it into a fixed personality label.

The core architecture is intentionally simple:

```text
Main Agent
   ↓
Human Decision Skill
   ↓  human reaction matters?
   ├─ no  → answer normally
   └─ yes
        ↓
Emotional World Model Sub-agent
        ↓
multiple emotional hypotheses
        ↓
counterfactual future simulations
        ↓
Main Agent integrates the result
```

## Why this exists

Most assistants jump directly from:

`current situation -> recommendation`

This project inserts an explicit simulation layer:

`world state + emotional hypothesis + action -> emotional update -> behavior -> next world state`

The goal is not to "read people's minds." The goal is to reason more carefully about management, negotiation, persuasion, stakeholder alignment, customer response, and other situations where human reactions shape what happens next.

## Repository structure

```text
.
├── README.md
├── SKILL.md
├── agents/
│   └── emotional-world-model.md
├── schemas/
│   └── simulation.schema.json
├── examples/
│   ├── management.md
│   └── negotiation.md
└── evals/
    └── scenarios.md
```

## How to use it

1. Load `SKILL.md` into the main agent's skill/instruction system.
2. Let the skill decide whether human emotional dynamics materially affect the task.
3. If they do, invoke the sub-agent defined in `agents/emotional-world-model.md`.
4. Pass observable context, actors, goals, constraints, candidate actions, and unknowns.
5. Ask the sub-agent to return structured output compatible with `schemas/simulation.schema.json`.
6. The main agent — not the sub-agent — makes the final recommendation.

## Design principles

- **Emotion is a hypothesis, not a fact.**
- **Situation over personality labels.** Store observations such as `context -> action -> observed response`, not "Person X is difficult."
- **Counterfactuals over single predictions.** Compare Action A, Action B, and no-op when useful.
- **Three steps is usually enough.** The simulator should roll branches forward without pretending long-range predictions are certain.
- **The main agent owns the decision.** The sub-agent is a simulator, not an authority.
- **Do not invoke on everything.** Pure coding, factual retrieval, and deterministic tasks should remain cheap and direct.

## Example prompt to the main agent

```text
I am about to propose a small AI pilot to a cautious stakeholder.
Compare pushing for approval now, proposing a reversible pilot,
and waiting another week.
```

The skill should detect that stakeholder reaction matters, call the Emotional World Model sub-agent, and return several plausible trajectories instead of one confident story.

## Status

This is an early PoC focused on prompt/agent architecture rather than a trained emotional world model. A useful next step is to run the eval scenarios against multiple models and compare:

- recommendation quality
- uncertainty discipline
- frequency of unsupported mind-reading
- whether counterfactual simulation improves decisions
- token/cost overhead from invoking the sub-agent

## Research inspiration

Large Emotional World Model (LEWM): arXiv:2512.24149

This repository is an independent experimental implementation inspired by the paper's framing; it is not an official implementation of the authors' model.
