import json
import unittest
from copy import deepcopy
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
