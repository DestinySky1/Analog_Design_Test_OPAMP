import unittest
from contextlib import chdir
from pathlib import Path
from tempfile import TemporaryDirectory

from check_round_layout import layout_error


class RoundLayoutTest(unittest.TestCase):
    def test_supported_paths(self):
        for path in (
            "README.md", "model/Modelfile_180n.scs", "sim/measure.py",
            "round12/README.md", "round12/figures/variant/performance.pdf",
            "round12/tb/variant/check.py", "round12/reports/设计报告.pdf",
        ):
            with self.subTest(path=path):
                self.assertIsNone(layout_error(path))

    def test_rnl_location(self):
        self.assertIsNone(layout_error("round6/schematics/ota.rnl.sp"))
        self.assertIsNotNone(layout_error("round6/netlists/ota.rnl.sp"))
        with TemporaryDirectory() as directory, chdir(directory):
            source = Path("round6/netlists/ota.sp")
            source.parent.mkdir(parents=True)
            for text, expected in (("* @RNL(type=header) { }", True), ("Vdd vdd 0 1.1", False)):
                source.write_text(text)
                self.assertEqual(bool(layout_error(source)), expected)

    def test_misplaced_round_materials(self):
        for path in (
            "reference/OTA_schematic.scs", "report/ota.pdf", "ota.cir",
            "round6/ota.cir", "round6/netlists", "round6/variant/ota.cir",
            "Round6/netlists/ota.cir", "sim/round6/check.py",
        ):
            with self.subTest(path=path):
                self.assertIsNotNone(layout_error(path))
