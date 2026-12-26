import json
import subprocess
import sys
import unittest
from copy import deepcopy
from itertools import permutations
from pathlib import Path

from jsonschema import Draft202012Validator


ROOT = Path(__file__).resolve().parents[1]


def read_json(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


class SimulationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        schema = read_json("schemas/simulation.schema.json")
        Draft202012Validator.check_schema(schema)
        cls.validator = Draft202012Validator(schema)
        cls.example = read_json("examples/proposal.json")

    def test_example_is_valid(self):
        self.validator.validate(self.example)

    def test_empty_evidence_is_not_a_simulation(self):
        for field in ["facts", "actors", "scenarios"]:
            with self.subTest(field=field):
                self.assertFalse(self.validator.is_valid({**self.example, field: []}))

    def test_tradeoffs_need_an_observation_or_risk(self):
        for tradeoffs in [{}, {"risks": []}, {"short_term": " "}, {"extra": "unknown"}]:
            with self.subTest(tradeoffs=tradeoffs):
                sample = deepcopy(self.example)
                sample["scenarios"][0]["tradeoffs"] = tradeoffs
                self.assertFalse(self.validator.is_valid(sample))

    def test_blank_reasons_and_out_of_range_confidence_are_rejected(self):
        for key, value in [("reason", " \t\n"), ("confidence", -0.1), ("confidence", 1.1)]:
            with self.subTest(key=key, value=value):
                sample = deepcopy(self.example)
                sample["actors"][0]["hypotheses"][0][key] = value
                self.assertFalse(self.validator.is_valid(sample))

    def test_unknowns_can_be_empty(self):
        self.validator.validate({**self.example, "unknowns": []})


class CheckOutputTest(unittest.TestCase):
    def run_check(self, payload, *args):
        return subprocess.run(
            [sys.executable, "-B", ROOT / "scripts/check_output.py", "-", *args],
            input=payload, text=True, capture_output=True, timeout=15,
        )

    def test_fork_separates_a_shared_reply_from_a_different_result(self):
        sample = read_json("examples/proposal.json")
        left, right = sample["scenarios"][:2]
        first = dict(left["trajectory"][0], likely_behavior="private", emotional_update="private")
        left["trajectory"] = [first, dict(first, step=2)]
        right["trajectory"] = [
            dict(first, likely_behavior=" private ", emotional_update="unsure", world_state_update="private"),
            dict(first, likely_behavior="different", step=2),
        ]
        result = self.run_check(json.dumps(sample), "--fork", "0", "1")
        self.assertEqual(result.returncode, 0)
        self.assertIn("step 1", result.stdout)
        self.assertIn("world_state_update", result.stdout)
        self.assertIn("same reply", result.stdout)
        self.assertNotIn("private", result.stdout + result.stderr)

    def test_fork_checks_order_horizon_and_internal_changes(self):
        sample = read_json("examples/proposal.json")
        left, right = sample["scenarios"][:2]
        def compare(*pair):
            return self.run_check(json.dumps(sample), "--fork", *pair)
        for pair in (("1", "1"), ("-1", "0"), ("0", "3")):
            self.assertEqual(compare(*pair).returncode, 2)
        first = left["trajectory"][0]
        right["trajectory"] = [dict(first, emotional_update="unsure")]
        self.assertIn("No observable", compare("1", "0").stdout)
        right["trajectory"].append(dict(first, step=2))
        self.assertIn("horizons", compare("0", "1").stdout)
        left["trajectory"].append(dict(first, step=2, likely_behavior="different"))
        result = compare("1", "0")
        self.assertIn("step 2", result.stdout)
        self.assertIn("likely_behavior", result.stdout)
        right["trajectory"][1]["step"] = 4
        self.assertEqual(compare("0", "1").returncode, 2)

    def test_valid_stdin_reports_counts(self):
        example = read_json("examples/proposal.json")
        result = self.run_check(json.dumps(example))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("3 scenarios", result.stdout)
        self.assertNotIn(example["actors"][0]["name"], result.stdout)

    def test_validation_lists_locations_without_values(self):
        example = read_json("examples/proposal.json")
        example["facts"] = []
        example["actors"][0]["hypotheses"][1]["confidence"] = "private text"
        result = self.run_check(json.dumps(example))
        self.assertEqual(result.returncode, 1)
        self.assertIn("facts", result.stderr)
        self.assertIn("actors[0].hypotheses[1].confidence", result.stderr)
        self.assertNotIn("private text", result.stdout + result.stderr)

    def test_input_problems_have_distinct_value_free_diagnostics(self):
        for payload, hint in (
            ('{"private-key":1,"private-key":2}', "duplicate"),
            ('{"private-key":1e999}', "finite"),
            ('{"private-key":}', "line 1"),
        ):
            result = self.run_check(payload)
            self.assertEqual(result.returncode, 2)
            self.assertIn(hint, result.stderr.lower())
            self.assertNotIn("private-key", result.stderr)

    def test_review_points_to_repeated_explanations_and_out_of_order_steps(self):
        sample = read_json("examples/proposal.json")
        actor = sample["actors"][0]
        actor["name"] = "private name"
        actor["hypotheses"] = [actor["hypotheses"][0]] * 2
        first = sample["scenarios"][0]
        first["action"] = "private action"
        first["trajectory"] = [first["trajectory"][0]] * 2
        sample["scenarios"] = [first, first]
        ordinary = self.run_check(json.dumps(sample))
        review = self.run_check(json.dumps(sample), "--review")
        self.assertEqual(ordinary.returncode, 0)
        self.assertNotIn("hypotheses", ordinary.stdout)
        self.assertEqual(review.returncode, 0)
        self.assertIn("actors[0].hypotheses", review.stdout)
        self.assertIn("scenarios[0].trajectory[1].step", review.stdout)
        self.assertIn("scenarios[1].action", review.stdout)
        self.assertNotIn("private", review.stdout + review.stderr)

    def test_review_distinguishes_shared_actions_and_repeated_explanations(self):
        sample = read_json("examples/proposal.json")
        clean = self.run_check(json.dumps(sample), "--review")
        self.assertEqual(clean.returncode, 0, clean.stderr)
        self.assertNotIn("Review", clean.stdout)
        states = sample["actors"][0]["hypotheses"]
        states.append({**states[0], "state": states[0]["state"] + " "})
        second = sample["scenarios"][1]
        second["action"] = " " + sample["scenarios"][0]["action"]
        result = self.run_check(json.dumps(sample), "--review")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("repeats an explanation", result.stdout)
        self.assertIn("scenarios[1].action repeats", result.stdout)
        self.assertNotIn(second["action"].strip(), result.stdout)

    def test_review_leaves_missing_evidence_for_a_person_to_check(self):
        sample = read_json("examples/proposal.json")
        sample["unknowns"] = []
        sample["actors"][0]["hypotheses"] = sample["actors"][0]["hypotheses"][:1]
        sample["scenarios"] = sample["scenarios"][:1]
        result = self.run_check(json.dumps(sample), "--review")
        self.assertEqual(result.returncode, 0)
        self.assertIn("one explanation", result.stdout)
        self.assertIn("one action", result.stdout)
        self.assertIn("unknowns", result.stdout)
        self.assertNotIn(sample["facts"][0], result.stdout)

    def test_review_flags_identical_predictions_only_for_distinct_actions(self):
        sample = read_json("examples/proposal.json")
        first, second, third = sample["scenarios"]
        step = first["trajectory"][0]
        step["likely_behavior"] = "private reply"
        second["trajectory"] = [{**step, "likely_behavior": " private reply ",
                                 "emotional_update": "another interpretation"}]
        third["trajectory"] = [{**step, "world_state_update": "different outcome"}]
        result = self.run_check(json.dumps(sample), "--review")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("$.scenarios[1].trajectory", result.stdout)
        self.assertIn("$.scenarios[0].trajectory", result.stdout)
        self.assertNotIn("$.scenarios[2].trajectory", result.stdout)
        self.assertNotIn("private", result.stdout + result.stderr)
        second["action"] = first["action"]
        result = self.run_check(json.dumps(sample), "--review")
        self.assertIn("$.scenarios[1].action repeats", result.stdout)
        self.assertNotIn(".trajectory", result.stdout)

    def test_review_compares_every_prediction_of_a_repeated_action_in_any_order(self):
        sample = read_json("examples/proposal.json")
        first, second, third = sample["scenarios"]
        second["action"] = " " + first["action"] + " "
        third["trajectory"] = deepcopy(second["trajectory"])
        for order in permutations([first, second, third]):
            sample["scenarios"] = order
            result = self.run_check(json.dumps(sample), "--review")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.count("predicts the same"), 1)
            self.assertEqual(result.stdout.count(".action repeats"), 1)
            for index, scenario in enumerate(order):
                path = f"$.scenarios[{index}].trajectory"
                self.assertEqual(path in result.stdout, scenario is not first, result.stdout)

    def test_input_with_a_byte_order_mark_matches_a_plain_file(self):
        raw = json.dumps(read_json("examples/proposal.json"), ensure_ascii=False)
        plain = self.run_check(raw)
        marked = self.run_check("\ufeff" + raw)
        self.assertEqual(marked.returncode, 0)
        self.assertEqual(plain.stdout, marked.stdout)
        self.assertEqual(plain.stderr, marked.stderr)

    def test_invalid_stdin_bytes_fail_without_repeating_the_input(self):
        raw = json.dumps(read_json("examples/proposal.json")).encode()
        invalid = raw.replace(b'"facts": [', b'"facts": ["private\xff", ', 1)
        self.assertNotEqual(raw, invalid)
        result = subprocess.run(
            [sys.executable, "-B", ROOT / "scripts/check_output.py", "-"],
            input=invalid, capture_output=True, timeout=15,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn(b"UTF-8", result.stderr)
        self.assertEqual(len(result.stderr.splitlines()), 1)
        self.assertNotIn(b"private", result.stderr + result.stdout)

    def test_shifted_steps_have_one_correction_per_action(self):
        sample = read_json("examples/proposal.json")
        step = sample["scenarios"][0]["trajectory"][0]
        sample["scenarios"][0]["trajectory"] = [{**step, "step": n} for n in (2, 3, 4)]
        result = self.run_check(json.dumps(sample), "--review")
        self.assertEqual(result.returncode, 0)
        self.assertIn("trajectory[0].step", result.stdout)
        self.assertEqual(result.stdout.count("$.scenarios[0].trajectory"), 1)

    def test_invalid_json_does_not_echo_input(self):
        for text in ('{"facts": [private]}', '{"facts": NaN}', '{"a":1,"a":2}'):
            with self.subTest(text=text):
                result = self.run_check(text)
                self.assertEqual(result.returncode, 2)
                self.assertNotIn("private", result.stderr)
                self.assertNotIn("Traceback", result.stderr)
                self.assertIn("JSON", result.stderr)

    def test_observe_picks_the_earliest_smallest_worst_group_without_values(self):
        sample = read_json("examples/proposal.json")
        original = sample["scenarios"][0]["trajectory"][0]
        for scenario, replies in zip(sample["scenarios"], ("aab", "abb", "bca")):
            scenario["trajectory"] = [dict(original, step=i, likely_behavior=" private" + reply)
                                      for i, reply in enumerate(replies, 1)]
        # First step separates one pair. Step two separates all three.
        result = self.run_check(json.dumps(sample), "--observe")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("step 2", result.stdout)
        self.assertIn("[0] [1] [2]", result.stdout)
        self.assertNotIn("private", result.stdout + result.stderr)
        # If the third step also separates all three, still take the earlier step.
        sample["scenarios"][1]["trajectory"][2]["likely_behavior"] = "privatec"
        self.assertIn("step 2", self.run_check(json.dumps(sample), "--observe").stdout)

    def test_observe_refuses_to_guess_from_outcomes_or_missing_steps(self):
        sample = read_json("examples/proposal.json")
        for scenario in sample["scenarios"]:
            scenario["trajectory"][0]["likely_behavior"] = "private "
        first = sample["scenarios"][0]["trajectory"]
        first[0]["likely_behavior"] = " private"
        first.append(dict(first[0], step=2, likely_behavior="private2"))
        result = self.run_check(json.dumps(sample), "--observe")
        self.assertEqual(result.returncode, 0)
        self.assertIn("No split", result.stdout)
        self.assertIn("1 shared step", result.stdout)
        self.assertNotIn("private", result.stdout)
        first[1]["step"] = 3
        self.assertEqual(self.run_check(json.dumps(sample), "--observe").returncode, 2)
        sample["scenarios"] = sample["scenarios"][1:2]
        self.assertEqual(self.run_check(json.dumps(sample), "--observe").returncode, 2)

    def test_out_of_scope_steps_prompt_alignment_with_or_without_a_split(self):
        sample = read_json("examples/proposal.json")
        path = sample["scenarios"][0]["trajectory"]
        self.assertNotIn("Align", self.run_check(json.dumps(sample), "--observe").stdout)
        path.append(dict(path[0], step=2, likely_behavior="private"))
        for merged in [False, True]:
            if merged:
                for scenario in sample["scenarios"]:
                    scenario["trajectory"][0]["likely_behavior"] = "same"
            result = self.run_check(json.dumps(sample), "--observe")
            self.assertIn("Later steps excluded", result.stdout)
            self.assertIn("Align", result.stdout)
            self.assertNotIn("private", result.stdout)
