import unittest

from check_round_layout import layout_error


class RoundLayoutTest(unittest.TestCase):
    def test_supported_paths(self):
        for path in (
            "README.md", "model/Modelfile_180n.scs", "sim/measure.py",
            "round12/README.md", "round12/design/variant/ota.cir",
            "round12/tb/variant/check.py", "round12/reports/设计报告.pdf",
        ):
            with self.subTest(path=path):
                self.assertIsNone(layout_error(path))

    def test_misplaced_round_materials(self):
        for path in (
            "reference/OTA_schematic.scs", "report/ota.pdf", "ota.cir",
            "round6/ota.cir", "round6/netlists", "round6/variant/ota.cir",
            "Round6/netlists/ota.cir", "sim/round6/check.py",
        ):
            with self.subTest(path=path):
                self.assertIsNotNone(layout_error(path))
