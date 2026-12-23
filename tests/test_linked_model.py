"""Verify the fictional workbook package and exercise Calc on disposable copies."""
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

CASE = Path(__file__).resolve().parents[1] / "examples" / "linked"
MODEL = CASE / "equipment-decision.xlsx"
KEY = json.loads((CASE / "reference.json").read_text())
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
SHEETS = ["Decision", "Assumptions", "Forecast", "Opening"]
METRICS = {"recognized_revenue": 10, "interest": 15, "net_income": 18,
           "ar": 24, "ap": 28, "tax_payable": 30, "net_equipment": 37,
           "debt": 42, "retained_earnings": 47, "cfo": 51, "cash": 54,
           "total_assets": 62}


def read_case(path):
    result = {}
    with zipfile.ZipFile(path) as package:
        for i, sheet in enumerate(SHEETS, start=1):
            root = ET.fromstring(package.read(f"xl/worksheets/sheet{i}.xml"))
            for cell in root.iter(NS + "c"):
                value = cell.findtext(NS + "v")
                if value is not None and cell.get("t", "n") == "n":
                    value = float(value)
                result[sheet, cell.get("r")] = value
    return result


def edited_copy(path, edits):
    """Only touch controls on an isolated synthetic fixture. Remove all formula caches."""
    with zipfile.ZipFile(MODEL) as src, zipfile.ZipFile(path, "x", zipfile.ZIP_DEFLATED) as dst:
        for name in src.namelist():
            data = src.read(name)
            match = re.fullmatch(r"xl/worksheets/sheet(\d+)\.xml", name)
            if match:
                sheet = SHEETS[int(match.group(1)) - 1]
                root = ET.fromstring(data)
                for cell in root.iter(NS + "c"):
                    key = sheet, cell.get("r")
                    if key in edits or cell.find(NS + "f") is not None:
                        for prior in cell.findall(NS + "v"):
                            cell.remove(prior)
                        cell.attrib.pop("t", None)
                    if key in edits and edits[key] is not None:
                        new = edits[key]
                        if isinstance(new, str):
                            cell.set("t", "str")
                        ET.SubElement(cell, NS + "v").text = str(new)
                data = ET.tostring(root, encoding="utf-8", xml_declaration=True)
            dst.writestr(name, data)


def recalculate(path, out, profile):
    # One process per workbook bounds memory on Calc builds that retain import buffers.
    subprocess.run([shutil.which("soffice"), f"-env:UserInstallation={profile.as_uri()}",
                    "--headless", "--convert-to", "xlsx", "--outdir", str(out), str(path)],
                   check=True, timeout=120, capture_output=True,
                   env={**os.environ, "MAX_CONCURRENCY": "1"})
    return out / path.name


class LinkedWorkbook(unittest.TestCase):
    def assert_scenario(self, data, case):
        for name, values in {**KEY["common"], **KEY["cases"][case]}.items():
            for col, expected in zip("CDE", values):
                self.assertAlmostEqual(data["Forecast", f"{col}{METRICS[name]}"],
                                       expected, places=6, msg=f"{case} {name} {col}")
        for col in "CDE":
            v = lambda row: data["Forecast", f"{col}{row}"]
            self.assertAlmostEqual(v(62), v(63) + v(64))
            self.assertAlmostEqual(v(51), v(55))
            self.assertAlmostEqual(v(54), v(50) + v(51) + v(52) + v(53))
            self.assertAlmostEqual(v(47), v(46) + v(18))
            self.assertAlmostEqual(v(58), v(54) - KEY["cash_floor"])
            self.assertEqual(v(59), "Below floor" if v(58) < 0 else "Floor met")
        for left, right in zip("CD", "DE"):
            for closing, opening in [(24,21), (28,25), (30,29), (34,32), (36,35),
                                     (42,39), (45,43), (47,46), (54,50)]:
                self.assertEqual(data["Forecast", f"{left}{closing}"],
                                 data["Forecast", f"{right}{opening}"])
        self.assertEqual(data["Decision", "C17"], "Defer" if case == "Slow" else "Floor met")

    def test_base_caches_and_identities(self):
        self.assert_scenario(read_case(MODEL), "Base")

    def test_workbook_dependencies(self):
        # Narrow grammar for this fixture. Inventory every formula and reject additions
        # outside its local, scalar vocabulary before interpreting references.
        functions = {"ABS", "AND", "CHOOSE", "COUNT", "COUNTIF", "IF", "IFERROR",
                     "INDEX", "INT", "MAX", "MIN", "NA", "OR", "SUM"}
        graph = {}
        pattern = re.compile(r"(?:(\w+)!)?\$?([A-E])\$?(\d+)(?::\$?([A-E])\$?(\d+))?")
        with zipfile.ZipFile(MODEL) as package:
            self.assertFalse(any(re.search("externalLinks|vbaProject|connections|embeddings", n, re.I)
                                 for n in package.namelist()))
            rels = [n for n in package.namelist() if n.endswith(".rels")]
            for name in rels:
                self.assertTrue(all(r.get("TargetMode") != "External"
                                    for r in ET.fromstring(package.read(name))))
            book = ET.fromstring(package.read("xl/workbook.xml"))
            tabs = book.findall(f".//{NS}sheet")
            self.assertEqual([t.attrib["name"] for t in tabs], SHEETS)
            self.assertTrue(all(t.get("state", "visible") == "visible" for t in tabs))
            for i, sheet in enumerate(SHEETS, start=1):
                root = ET.fromstring(package.read(f"xl/worksheets/sheet{i}.xml"))
                self.assertFalse(any(node.get("hidden") == "1" for node in root.iter()))
                for cell in root.iter(NS + "c"):
                    self.assertNotEqual(cell.get("t"), "e", (sheet, cell.get("r")))
                    formula = cell.findtext(NS + "f")
                    if formula is None:
                        continue
                    self.assertNotIn("#REF!", formula)
                    self.assertIsNotNone(cell.findtext(NS + "v"), (sheet, cell.get("r")))
                    self.assertLessEqual(set(re.findall(r"([A-Z]+)\(", formula)), functions)
                    edges = set()
                    for target, left, start, right, end in pattern.findall(formula):
                        self.assertIn(target or sheet, SHEETS)
                        for c in range(ord(left), ord(right or left) + 1):
                            for r in range(int(start), int(end or start) + 1):
                                edges.add((target or sheet, f"{chr(c)}{r}"))
                    graph[sheet, cell.get("r")] = edges
        finished = set()
        def visit(node, active):
            self.assertNotIn(node, active, f"circular dependency at {node}")
            if node in finished or node not in graph:
                return
            for edge in graph[node]:
                visit(edge, active | {node})
            finished.add(node)
        for node in graph:
            visit(node, set())

        def inputs_of(node):
            direct = graph.get(node)
            if direct is None:
                return {node}
            return set().union(*(inputs_of(dependency) for dependency in direct))

        # Price and volume determine earned revenue even if operating/financing data is absent.
        self.assertEqual(inputs_of(("Forecast", "C10")),
                         {("Assumptions", "C8"), ("Assumptions", "C9")})
        may_profit = inputs_of(("Forecast", "C18"))
        for row in (13, 14, 15, 18, 23, 24, 25):
            self.assertNotIn(("Assumptions", f"C{row}"), may_profit)
        may_cash = inputs_of(("Forecast", "C54"))
        self.assertIn(("Assumptions", "C13"), may_cash)
        self.assertNotIn(("Assumptions", "C18"), may_cash)
        self.assertNotIn(("Assumptions", "C10"), may_cash)


    @unittest.skipUnless(shutil.which("soffice"), "install LibreOffice Calc for native recalculation")
    def test_native_recalculation(self):
        variants = {
            "Base": {}, "Slow": {("Decision", "C5"): "Slow"},
            "Fast": {("Decision", "C5"): "Fast"},
            "unselected": {("Assumptions", "C24"): None},
            "selected": {("Assumptions", "C23"): None},
            "zero": {("Assumptions", "C23"): 0},
            "range": {("Assumptions", "D23"): 1.01},
            "unknown-opening": {("Opening", "C8"): None},
            "unbalanced": {("Opening", "C11"): 5900},
            "negative": {("Assumptions", "C11"): 12000},
            "invalid-case": {("Decision", "C5"): "Other"},
            "operating-gap": {("Assumptions", "D8"): None},
            "no-draw": {("Assumptions", "C13"): 0},
            "defer-capex": {("Assumptions", "C12"): 0},
            "early-breach": {("Decision", "C5"): "Slow", ("Assumptions", "E24"): None},
        }
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            out = root / "recalculated"
            out.mkdir()
            for case, edits in variants.items():
                edited_copy(root / f"{case}.xlsx", edits)
            for path in sorted(root.glob("*.xlsx")):
                recalculate(path, out, root / "profile")
            for case in variants:
                with self.subTest(case=case):
                    data = read_case(out / f"{case}.xlsx")
                    result = data["Decision", "C17"]
                    if case in KEY["cases"] or case == "unselected":
                        self.assert_scenario(data, "Base" if case == "unselected" else case)
                    elif case in {"selected","range","unknown-opening","invalid-case","operating-gap"}:
                        self.assertEqual(result, "Review inputs")
                        cell = "D12" if case in {"range", "operating-gap"} else "C12"
                        self.assertEqual(data["Decision", cell], "#N/A")
                        if case in {"range","operating-gap"}:
                            self.assertEqual(data["Decision", "C12"], 5660)
                        if case != "operating-gap":
                            self.assertEqual(data["Forecast", "C10"], 8000)
                    elif case == "unbalanced":
                        self.assertEqual(data["Forecast", "C65"], 100)
                        self.assertEqual(result, "Review inputs")
                    elif case == "negative":
                        self.assertEqual(data["Decision", "C12"], -840)
                        self.assertEqual(result, "Defer")
                    elif case in {"early-breach", "zero"}:
                        self.assertEqual(data["Decision", "C12"], 1660)
                        self.assertEqual(result, "Defer")
                    elif case == "no-draw":
                        self.assertEqual(data["Decision", "C12"], 3660)
                        self.assertEqual(data["Forecast", "D15"], 40)
                        self.assertEqual(result, "Defer")
                    elif case == "defer-capex":
                        self.assertEqual(data["Decision", "C12"], 10460)
                        self.assertEqual(data["Forecast", "C14"], 0)
                        self.assertEqual(result, "Floor met")

    @unittest.skipUnless(shutil.which("soffice"), "install LibreOffice Calc for native recalculation")
    def test_native_input_dependencies(self):
        # Freeze the cells that must change AND those that must stay knowable.
        # Expected values are from the fictional ledger, not the workbook's caches.
        cases = {
            "unknown-draw": (
                {"C13": None},
                {"C10": 8000, "C15": 40, "C18": 528, "C40": "#N/A", "C41": 0,
                 "C51": -540, "C54": "#N/A", "D15": "#N/A"}, "Review inputs"),
            "unknown-floor": (
                {"C18": None},
                {"C18": 528, "C54": 5660, "C57": "#N/A", "C58": "#N/A",
                 "C59": "Input needed", "D54": 7668, "E54": 9309}, "Review inputs"),
            "unknown-supplier-cost": (
                {"C10": None},
                {"C10": 8000, "C11": "#N/A", "C18": "#N/A", "C23": 6000,
                 "C54": 5660, "C59": "Review inputs", "D54": "#N/A"}, "Review inputs"),
            "excess-principal": (
                {"C14": 6001},
                {"C10": 8000, "C18": 528, "C48": "Exceeds principal", "C41": "#N/A",
                 "C42": "#N/A", "C53": "#N/A", "C54": "#N/A"}, "Review inputs"),
            "exact-principal": (
                {"C14": 6000},
                {"C18": 528, "C48": "Eligible", "C41": 6000, "C42": 0, "C53": -4000,
                 "C54": -340, "D15": 0, "D48": "Exceeds principal"}, "Defer"),
            "known-breach-partial-accounts": (
                {"C10": None, "C11": 12000},
                {"C10": 8000, "C18": "#N/A", "C51": -7040, "C54": -840,
                 "C58": -5840, "C59": "Below floor", "D54": "#N/A"}, "Defer"),
            "unknown-life": (
                {"C19": None},
                {"C10": 8000, "C14": "#N/A", "C18": "#N/A", "C33": 4800,
                 "C51": -540, "C54": 5660}, "Review inputs"),
            "unknown-equity": (
                {"D15": None},
                {"C54": 5660, "D18": 1536, "D44": "#N/A", "D51": 1508,
                 "D54": "#N/A", "E18": 2052}, "Review inputs"),
        }
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            out = root / "results"
            out.mkdir()
            for case, (edits, expected, verdict) in cases.items():
                with self.subTest(case=case):
                    path = root / f"{case}.xlsx"
                    edited_copy(path, {("Assumptions", addr): val for addr, val in edits.items()})
                    data = read_case(recalculate(path, out, root / "profile"))
                    for address, value in expected.items():
                        self.assertEqual(data["Forecast", address], value, (case, address))
                    self.assertEqual(data["Decision", "C17"], verdict)
