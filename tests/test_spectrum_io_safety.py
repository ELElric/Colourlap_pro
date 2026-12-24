"""Regression checks for optical measurements and failed JSON exports."""
import tempfile
import unittest
from pathlib import Path

from colorlab_pro.exporters.json_exporter import export_spectrum, import_spectrum
from colorlab_pro.ui.utils.clipboard_parser import parse_spectrum_from_text


class SpectrumIOTest(unittest.TestCase):
    def test_mixed_columns(self) -> None:
        data = parse_spectrum_from_text(
            "\ufeff400    1\n410,NaN\n420\t\t9\n430,inf\n440\t2\n450,3"
        )
        self.assertEqual(data.wavelengths.tolist(), [400, 440, 450])
        self.assertEqual(data.values.tolist(), [1, 2, 3])

    def test_failed_replacement(self) -> None:
        data = parse_spectrum_from_text("400 1\n410 2")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "data.json"
            export_spectrum(data, path)
            data.meta["invalid"] = float("nan")
            with self.assertRaises(ValueError):
                export_spectrum(data, path)
            self.assertEqual(list(path.parent.iterdir()), [path])
            self.assertEqual(import_spectrum(path).values.tolist(), [1, 2])
