"""Recalculate formulas copied directly from the model review template."""
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

try:
    import openpyxl
    from openpyxl.formula.translate import Translator
except ImportError:
    openpyxl = None

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(openpyxl and shutil.which("soffice"), "requires openpyxl and LibreOffice Calc")
class TransferControls(unittest.TestCase):
    def test_published_cash_and_age_guards(self):
        text = (ROOT / "templates/model-review.md").read_text()
        formulas = dict(re.findall(r"^([D-H]2) (=[^\n]+)$", text, re.MULTILINE))
        self.assertEqual(set(formulas), {"D2", "E2", "F2", "G2", "H2"})
        cash = [
            ((-100, 50, 4, 900, 10), 710),
            ((-100, 50, 4, 900, 0), 800),
            ((None, 50, 4, 900, 10), None),
            ((-100, 50, 4, None, 10), None),
            ((-100, 50, 4, 900, 1.5), None),
            ((-100, -1, 4, 900, 10), None),
        ]
        # Only the variable cohort changes. The final all-zero pool is separate.
        variants = [
            ((1, 560, 400), "eligible", 850 / 1160),
            ((1, 560, 0), "eligible", 450 / 1160),
            ((1, 560, None), "review", None),
            ((None, None, None), "review", None),
            ((0, 560, None), "review", None),
            ((1, 20, 21), "review", None),
            ((0, None, None), "future", 450 / 600),
        ]
        cac_formula = re.search(r"In D2 use `(=[^`]+)`", text).group(1)
        acquisition = [(2650, 53, 50), (0, 53, 0), (None, 53, None),
                       (2650, 0, None), (2650, 2.5, None)]
        wb = openpyxl.Workbook()
        event = wb.active
        event.title = "Cash"
        for row, (inputs, _) in enumerate(cash, 2):
            for col, value in enumerate(inputs, 2):
                event.cell(row, col, value)
            event[f"G{row}"] = Translator(formulas["G2"], origin="G2").translate_formula(f"G{row}")
        for index in range(len(variants) + 1):
            sheet = wb.create_sheet(f"Age{index}")
            rows = [(1, 600, 450), variants[index][0], (0, None, None)] if index < len(variants) else [
                (1, 0, 0), (0, None, None), (0, None, None)]
            for row, inputs in enumerate(rows, 2):
                for col, value in enumerate(inputs, 1):
                    sheet.cell(row, col, value)
                for col in "DEF":
                    sheet[f"{col}{row}"] = Translator(formulas[col + "2"], origin=col + "2").translate_formula(f"{col}{row}")
            sheet["H2"] = formulas["H2"]
        paid = wb.create_sheet("Paid acquisition")
        for row, (spend, customers, _) in enumerate(acquisition, 2):
            paid.cell(row, 2, spend)
            paid.cell(row, 3, customers)
            paid[f"D{row}"] = Translator(cac_formula, origin="D2").translate_formula(f"D{row}")
        event_specs = dict(re.findall(r"^([KL]2) (=[^\n]+)$", text, re.MULTILINE))
        self.assertEqual(set(event_specs), {"K2", "L2"})
        histories = [((0, 0, 1, None), (3, 3)), ((0, None, 1, 0), (3, None)),
                     ((1, None, None, None), (1, 1)), ((0, 0, 0, 0), (None, None)),
                     ((0, None, 0, 0), (None, None))]
        for index, (history, _) in enumerate(histories):
            sheet = wb.create_sheet(f"History{index}")
            for row, flag in enumerate(history, 2):
                sheet.cell(row, 2, flag)
            for cell, expression in event_specs.items():
                sheet[cell] = expression
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            out = base / "checked"
            out.mkdir()
            wb.save(base / "controls.xlsx")
            wb.close()
            subprocess.run([shutil.which("soffice"), "-env:UserInstallation=" + (base / "profile").as_uri(),
                            "--headless", "--convert-to", "xlsx", "--outdir", str(out), str(base / "controls.xlsx")],
                           check=True, capture_output=True, timeout=120)
            checked = openpyxl.load_workbook(out / "controls.xlsx", data_only=True)
            for row, (_, expected) in enumerate(cash, 2):
                value = checked["Cash"][f"G{row}"].value
                self.assertEqual(None if value == "" else value, expected)
            for index, (_, status, rate) in enumerate(variants):
                sheet = checked[f"Age{index}"]
                self.assertEqual(sheet["D3"].value, status)
                value = sheet["H2"].value
                if rate is None:
                    self.assertIn(value, (None, ""))
                else:
                    self.assertAlmostEqual(value, rate)
            self.assertIn(checked[f"Age{len(variants)}"]["H2"].value, (None, ""))
            for row, (_, _, expected) in enumerate(acquisition, 2):
                value = checked["Paid acquisition"][f"D{row}"].value
                self.assertEqual(None if value == "" else value, expected)
            for index, (_, expected) in enumerate(histories):
                sheet = checked[f"History{index}"]
                observed = tuple(sheet[cell].value or None for cell in ("K2", "L2"))
                self.assertEqual(observed, expected)
            checked.close()
