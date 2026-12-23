"""Compare the published cash ceiling to an exhaustive, event-by-event cash ledger."""
import copy
import json
import random
import subprocess
import sys
import unittest
from pathlib import Path

from tools.order_cash import analyze


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples/stock-order.json"
CLI = [sys.executable, str(ROOT / "tools/order_cash.py")]


def evaluate_quantity(plan, quantity):
    cash = plan["opening_unrestricted"]
    path = [cash]
    for event in plan["events"]:
        cash += event["base_cash"]
        if quantity:
            cash -= event["setup_outflow"] + quantity * event["unit_outflow"]
        path.append(cash)
    return path


class CashCeiling(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads(EXAMPLE.read_text())

    def test_published_cli_and_next_unit(self):
        result = json.loads(subprocess.check_output(CLI, input=EXAMPLE.read_bytes()))
        self.assertEqual((result["maximum_feasible_units"], result["requested_peak_cash_gap"],
                          result["requested_first_cash_breach"]), (84, 640, "rent"))
        self.assertEqual([r["requested_cash"] for r in result["schedule"]],
                         [10650, 8750, 4510, 2810, 5910, 3990])
        self.assertEqual(min(evaluate_quantity(self.plan, 84)), 3450)
        self.assertEqual(min(evaluate_quantity(self.plan, 85)), 3410)

    def test_reordering_same_day_receipt(self):
        events = self.plan["events"]
        events[2], events[3] = events[3], events[2]
        self.assertEqual(analyze(self.plan)["maximum_feasible_units"], 109)

    def test_missing_opening_preserves_required_openings(self):
        self.plan["opening_unrestricted"] = None
        result = analyze(self.plan)
        self.assertEqual(result["status"], "opening_unknown")
        self.assertIsNone(result["maximum_feasible_units"])
        self.assertEqual((result["required_opening_for_requested"],
                          result["required_opening_for_zero_order"]), (11290, 7050))
        self.assertTrue(all(row["requested_cash"] is None for row in result["schedule"]))

    def test_no_feasible_plan_and_zero_units_are_distinct(self):
        self.plan["opening_unrestricted"] = 7049
        self.assertIsNone(analyze(self.plan)["maximum_feasible_units"])
        self.plan["opening_unrestricted"] = 7050
        self.plan["requested_units"] = 0
        result = analyze(self.plan)
        self.assertEqual(result["maximum_feasible_units"], 0)
        self.assertEqual(result["status"], "within_floor_and_capacity")
        self.assertEqual(result["requested_peak_cash_gap"], 0)

    def test_exhaustive_agreement_on_generated_ledgers(self):
        rng = random.Random(142577)
        for trial in range(240):
            plan = copy.deepcopy(self.plan)
            plan.update(opening_unrestricted=rng.randint(-10, 180), floor=rng.randint(0, 80),
                        capacity_units=rng.randint(0, 32), requested_units=rng.randint(0, 35))
            for event in plan["events"]:
                event.update(base_cash=rng.randint(-40, 75), setup_outflow=rng.randint(0, 20),
                             unit_outflow=rng.choice([0, 0, 1, 3, 7]))
            result = analyze(plan)
            feasible = [q for q in range(plan["capacity_units"] + 1)
                        if min(evaluate_quantity(plan, q)) >= plan["floor"]]
            with self.subTest(trial=trial):
                self.assertEqual(result["maximum_feasible_units"], max(feasible, default=None))
                requested = evaluate_quantity(plan, plan["requested_units"])
                self.assertEqual([r["requested_cash"] for r in result["schedule"]], requested)
                need = plan["floor"] - min(requested) + plan["opening_unrestricted"]
                self.assertEqual(result["required_opening_for_requested"], need)
                self.assertEqual(result["requested_peak_cash_gap"], max(0, plan["floor"] - min(requested)))

    def test_malformed_plans(self):
        for key,value in [("capacity_units", True), ("as_of", "2030-02-31"),
                          ("requested_units", 3.5), ("opening_unrestricted", "10650"),
                          ("currency", "pounds"), ("decimal_places", -1), ("events", [])]:
            with self.subTest(field=key), self.assertRaises(ValueError):
                analyze(dict(self.plan, **{key:value}))
        for key, value in [("date", "2029-01-01"), ("id", "opening"), ("id", "payroll"),
                           ("base_cash", None), ("unit_outflow", -1), ("setup_outflow", False)]:
            bad = copy.deepcopy(self.plan)
            bad["events"][1][key] = value
            with self.subTest(event_field=key), self.assertRaises(ValueError):
                analyze(bad)
        with self.assertRaises(ValueError):
            analyze(dict(self.plan, external_link="unsupported"))

    def test_cli_rejects_duplicate_fields_and_extraneous_arguments(self):
        for args, raw in [([], b'{"floor":1,"floor":2}'), (["extra"], EXAMPLE.read_bytes()),
                          ([], b"{invalid")]:
            run = subprocess.run(CLI + args, input=raw, capture_output=True)
            self.assertEqual(run.returncode, 2)
            self.assertEqual(run.stdout, b"")
            self.assertIn(b"Invalid order plan", run.stderr)
