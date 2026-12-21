"""Check a simulation against the bundled schema without printing its contents."""

import argparse
import json
import math
from pathlib import Path
import sys

from jsonschema import Draft202012Validator


SCHEMA = Path(__file__).resolve().parents[1] / "schemas/simulation.schema.json"


def unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate key")
    return result


def finite_number(text):
    number = float(text)
    if not math.isfinite(number):
        raise ValueError("Non-finite number")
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
    return f"{path} requires {error.validator} {error.validator_value}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="JSON file or - for standard input")
    args = parser.parse_args()
    try:
        text = sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8")
        data = json.loads(text, object_pairs_hook=unique_object, parse_constant=finite_number,
                          parse_float=finite_number)
    except json.JSONDecodeError as error:
        parser.error(f"Invalid JSON at line {error.lineno}, column {error.colno}")
    except (OSError, ValueError, RecursionError):
        parser.error("Check the UTF-8 JSON input for read errors, duplicate keys or invalid numbers")

    validator = Draft202012Validator(json.loads(SCHEMA.read_text(encoding="utf-8")))
    issues = dict.fromkeys(describe(error) for error in validator.iter_errors(data))
    if issues:
        for issue in issues:
            print(issue, file=sys.stderr)
        return 1
    print(f"Valid format. Checked {len(data['scenarios'])} scenarios.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
