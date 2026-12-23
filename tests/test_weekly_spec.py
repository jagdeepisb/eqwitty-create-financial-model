"""Exercise the published cell specification in a spreadsheet on disposable inputs."""
import csv
import re
import shutil
import subprocess
import tempfile
import unittest
from datetime import date, datetime
from pathlib import Path

try:
    import openpyxl
    from openpyxl.formula.translate import Translator
    from openpyxl.utils.datetime import from_excel
except ImportError:
    openpyxl = None


ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(openpyxl and shutil.which("soffice"), "requires openpyxl and LibreOffice Calc")
class WeeklySpecification(unittest.TestCase):
    def test_published_formulas_in_calc(self):
        spec = (ROOT / "workpapers/cash-13-weeks.md").read_text()
        formula_map = {}
        for line in spec.splitlines():
            fields = line.split("|")
            if len(fields) == 5:
                expressions = re.findall(r"`(=[^`]+)`", fields[3])
                if expressions:
                    formula_map[fields[1].strip()] = expressions

        with (ROOT / "examples/partial-cash-inputs.csv").open() as stream:
            events = list(csv.DictReader(stream))
        self.assertEqual(len(events), 13)
        day1 = date.fromisoformat(events[0]["week_start"])
        variants = {
            # (receipt curve, opening, overrides, required opening, first observation, peak)
            "base": ("base", 6200, {}, 6000, "NONE", 0),
            "delayed": ("delayed", 6200, {}, 7000, date(2028, 7, 16), 800),
            "unknown_cash": ("base", None, {}, 6000, "UNKNOWN", None),
            "opening_breach": ("base", 1700, {}, 6000, day1, 4300),
            "missing_flow": ("base", 6200, {"C8": None}, None, "UNKNOWN", None),
            "late_gap": ("delayed", 6200, {"G20": None}, None, date(2028, 7, 16), None),
            "exact_floor": ("base", 6000, {}, 6000, "NONE", 0),
            "wrong_sign": ("base", 6200, {"E8": -3500}, None, "UNKNOWN", None),
            "no_date": ("base", 6200, {"B2": None}, 6000, "UNKNOWN", 0),
            "tuesday": ("delayed", 6200, {"B2": date(2028, 7, 4)}, 7000, "UNKNOWN", 800),
            "timestamp": ("delayed", 6200, {"B2": datetime(2028, 7, 3, 12)}, 7000, "UNKNOWN", 800),
            "text_date": ("base", 6200, {"B2": "sometime next week"}, 6000, "UNKNOWN", 0),
            "invalid_floor": ("base", 6200, {"B4": -5}, None, "UNKNOWN", None),
        }
        workbook = openpyxl.Workbook()
        workbook.remove(workbook.active)
        for name, (curve, opening, overrides, *_) in variants.items():
            sheet = workbook.create_sheet(name)
            sheet["B2"], sheet["B3"], sheet["B4"] = day1, opening, 2000
            for i, event in enumerate(events, 8):
                start = date.fromisoformat(event["week_start"])
                self.assertEqual((start - day1).days, (i - 8) * 7)
                keys = [f"customer_{curve}_usd", "other_receipts_usd", "financing_receipts_usd",
                        "supplier_payments_usd", "operating_payments_usd", "other_payments_usd"]
                for j, key in enumerate(keys, 2):
                    sheet.cell(i, j, int(event[key]))
                for col in "AHIJKL":
                    origin = col + ("9" if col == "A" and i > 8 else "8")
                    formula = formula_map[col][-1 if origin == "A9" else 0]
                    sheet[f"{col}{i}"] = Translator(formula, origin=origin).translate_formula(f"{col}{i}")
            for cell in ("B22", "B23", "B24"):
                sheet[cell] = formula_map[cell][0]
            for cell, value in overrides.items():
                sheet[cell] = value

        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            source = work / "weekly.xlsx"
            workbook.save(source)
            out = work / "out"
            out.mkdir()
            subprocess.run([shutil.which("soffice"), "-env:UserInstallation=" + (work / "profile").as_uri(),
                            "--headless", "--convert-to", "xlsx", "--outdir", str(out), str(source)],
                           check=True, capture_output=True, timeout=120)
            result = openpyxl.load_workbook(out / source.name, data_only=True)
            for name, (_, _, _, want_open, want_first, want_gap) in variants.items():
                with self.subTest(name=name):
                    sheet = result[name]
                    for cell, expected in zip(("B22", "B23", "B24"), (want_open, want_first, want_gap)):
                        value = sheet[cell].value
                        if isinstance(expected, date):
                            if isinstance(value, (float, int)):
                                value = from_excel(value)
                            value = value.date()
                        self.assertEqual(None if value == "" else value, expected, (name, cell))
            for variant, moves in (("base", [-4000, 2000, -500, 2700]), ("delayed", [-4000, -500, -500, 5200])):
                balance = 6200
                for i, change in enumerate(moves + [0] * 9, 8):
                    balance += change
                    self.assertEqual(result[variant][f"H{i}"].value, change)
                    self.assertEqual(result[variant][f"J{i}"].value, balance)
            result.close()
