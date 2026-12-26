"""Check a simulation against the bundled schema without printing its contents."""

import argparse
import json
import math
from pathlib import Path
import sys

from jsonschema import Draft202012Validator


SCHEMA = Path(__file__).resolve().parents[1] / "schemas/simulation.schema.json"


class InputProblem(ValueError):
    pass


def unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise InputProblem("Duplicate JSON key. Keep one value per field.")
    return result


def finite_number(text):
    number = float(text)
    if not math.isfinite(number):
        raise InputProblem("JSON numbers must be finite.")
    return number


def describe(error):
    path = "$"
    for part in error.absolute_path:
        path += f"[{part}]" if isinstance(part, int) else f".{part}"
    if error.validator == "required":
        missing = [name for name in error.validator_value if name not in error.instance]
        return f"{path} needs {', '.join(missing)}"
    if error.validator == "anyOf":
        return f"{path} needs a short-term effect, long-term effect or risk"
    if error.validator == "pattern":
        return f"{path} cannot be blank"
    if error.validator == "minItems":
        return f"{path} needs at least one item"
    if error.validator == "type":
        return f"{path} must have type {error.validator_value}"
    if error.validator in ("minimum", "maximum"):
        return f"{path} is outside the allowed range ({error.validator} {error.validator_value})"
    return f"{path} does not match the schema"


def review(data):
    for index, actor in enumerate(data["actors"]):
        states = {item["state"].strip() for item in actor["hypotheses"]}
        field = f"$.actors[{index}].hypotheses"
        if len(states) == 1:
            yield f"{field} has one explanation. Check for other constraints."
        elif len(states) < len(actor["hypotheses"]):
            yield f"{field} repeats an explanation. Check the evidence for each alternative."

    actions = {}
    predictions = {}
    for index, scenario in enumerate(data["scenarios"]):
        field = f"$.scenarios[{index}]"
        action = scenario["action"].strip()
        first = actions.setdefault(action, index)
        if first != index:
            yield f"{field}.action repeats $.scenarios[{first}].action. Compare the consequences."
        prediction = tuple((step["likely_behavior"].strip(), step["world_state_update"].strip())
                           for step in scenario["trajectory"])
        previous_action, match = predictions.setdefault(prediction, (action, index))
        if previous_action != action:
            yield (f"{field}.trajectory predicts the same behavior and outcome as "
                   f"$.scenarios[{match}].trajectory. What would distinguish these actions?")
        for position, entry in enumerate(scenario["trajectory"]):
            if entry["step"] != position + 1:
                yield f"{field}.trajectory[{position}].step should be {position + 1}. Renumber from here."
                break
    if len(actions) == 1:
        yield "$.scenarios has one action. Consider the cost of waiting."
    if not data["unknowns"]:
        yield "$.unknowns is empty. Check for missing facts that affect the decision."


def first_fork(scenarios, left, right):
    if left == right or not all(0 <= i < len(scenarios) for i in (left, right)):
        raise InputProblem("Choose two different scenario indexes, starting at 0.")
    paths = [scenarios[i]["trajectory"] for i in (left, right)]
    if any(step["step"] != n for path in paths for n, step in enumerate(path, 1)):
        raise InputProblem("Renumber both trajectories from step 1 before comparing.")
    for n, (a, b) in enumerate(zip(*paths), 1):
        changed = [key for key in ("likely_behavior", "world_state_update")
                   if a[key].strip() != b[key].strip()]
        if changed:
            hint = "Which response could you check before committing?"
            if changed == ["world_state_update"]:
                hint = "You predict the same reply. What would explain the different consequences?"
            return f"First difference at step {n} ({', '.join(changed)}). {hint}"
    if len(paths[0]) != len(paths[1]):
        return "Shared steps match. Align the horizons before comparing later consequences."
    return "No observable difference in the text. What evidence could change your next move?"


def observation(scenarios):
    """Pick one shared step by the largest group of identical predicted replies."""
    if len(scenarios) < 2:
        raise InputProblem("Choose at least two scenarios to compare.")
    paths = [s["trajectory"] for s in scenarios]
    if any(step["step"] != n for path in paths for n, step in enumerate(path, 1)):
        raise InputProblem("Renumber every trajectory from step 1 before comparing.")
    horizon = min(map(len, paths))
    best_size = len(paths)
    split = None
    for n, steps in enumerate(zip(*paths), 1):
        groups = {}
        for i, item in enumerate(steps):
            groups.setdefault(item["likely_behavior"].strip(), []).append(i)
        worst = max(map(len, groups.values()))
        if worst < best_size:
            best_size = worst
            split = n, list(groups.values())

    scope = f"{horizon} shared step{'s' if horizon != 1 else ''}."
    if any(len(path) > horizon for path in paths):
        scope += " Later steps excluded. Align time units and extend shorter paths before comparing further."
    if split is None:
        return f"No split by predicted reply across {scope} What else could you observe?"
    n, groups = split
    indexes = " ".join(map(str, groups))
    return (f"Compare replies at step {n} across {scope} "
            f"Groups by wording: {indexes}. Largest group: {best_size}. "
            "Would these replies actually lead to different decisions?")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("input", help="JSON file or - for standard input")
    parser.add_argument("--review", action="store_true",
                        help="flag repeated options, missing comparisons and step order without printing input values")
    parser.add_argument("--fork", type=int, nargs=2, metavar=("LEFT", "RIGHT"),
                        help="find the first difference in predicted behavior or outcome (zero-based indexes)")
    parser.add_argument("--observe", action="store_true",
                        help="find one shared step that best separates scenarios by predicted reply text")
    args = parser.parse_args()
    try:
        raw = sys.stdin.buffer.read() if args.input == "-" else Path(args.input).read_bytes()
        text = raw.decode("utf-8-sig")
        data = json.loads(text, object_pairs_hook=unique_object, parse_constant=finite_number,
                          parse_float=finite_number)
    except json.JSONDecodeError as error:
        parser.exit(2, f"Invalid JSON at line {error.lineno}, column {error.colno}.\n")
    except InputProblem as error:
        parser.exit(2, f"{error}\n")
    except (OSError, UnicodeError):
        parser.exit(2, "Cannot read the input. Check the file and its UTF-8 encoding.\n")
    except (ValueError, RecursionError):
        parser.exit(2, "Check JSON nesting and number sizes.\n")

    validator = Draft202012Validator(json.loads(SCHEMA.read_text(encoding="utf-8")))
    issues = dict.fromkeys(describe(error) for error in validator.iter_errors(data))
    if issues:
        for issue in issues:
            print(issue, file=sys.stderr)
        return 1
    try:
        if args.fork:
            fork = first_fork(data["scenarios"], *args.fork)
        if args.observe:
            split = observation(data["scenarios"])
    except InputProblem as error:
        parser.exit(2, f"{error}\n")
    print(f"Valid format. Checked {len(data['scenarios'])} scenarios.")
    if args.fork:
        print(fork)
    if args.observe:
        print(split)
    if args.review:
        for issue in review(data):
            print(f"Review {issue}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
