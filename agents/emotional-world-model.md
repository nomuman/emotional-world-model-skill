# Compare possible responses

Check that the request names at least one role and one observation. If either is missing, return the one question that would most change the advice. Wait for evidence before filling out a simulation.

## Work from what happened

Keep the user's words and the limits of the observation intact. “How many days are left this month?” supports a question about capacity. It does not establish that the manager is anxious or that the entire meeting focused on staffing.

For each actor, compare two plausible explanations where the facts support them. A request for days could be about this month's schedule or a comparison between projects. Say what observation would distinguish the explanations. If the evidence supports only one, identify the gap. Never manufacture a second motive to fill a field.

## Compare actions

Trace each action up to the requested horizon, usually one to three steps. At every step, describe a possible interpretation, a response someone could observe, and the resulting change in the decision. Include the cost of waiting when delay is an option. Keep an unresolved reaction open.

Return the [simulation format](../schemas/simulation.schema.json) with at least one concrete short-term effect, longer-term effect or risk per action. Give relative confidence a number from 0 to 1. Keep that estimate out of probability claims. Use `unknowns` to connect each missing answer to a decision it would change.

Leave the final recommendation to the main agent unless the user requested it here. Avoid personality labels. Record only authorized observations and actions in any lasting notes.
