"""Exercise the import/export checker with synthetic voyage records."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.csv_check import check_tast, print_delta


class CsvCheckTests(unittest.TestCase):
    def report(self, imported, exported):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "import.csv"
            target = Path(directory) / "export.csv"
            source.write_text("Voyage_ID,Ship\n" + imported, encoding="utf-8")
            target.write_text("VoyageID,Ship\n" + exported, encoding="utf-8")
            with redirect_stdout(StringIO()) as output:
                delta = check_tast(source, target)
                print_delta(delta)
            return output.getvalue()

    def test_report_unpaired_rows_in_either_file(self):
        row = "17,Example\n"
        self.assertIn("17/<missing>", self.report(row, ""))
        self.assertIn("<missing>/17", self.report("", row))

    def test_report_both_ids_when_they_differ(self):
        self.assertIn("17/23", self.report("17,Example\n", "23,Example\n"))

    def test_field_difference_keeps_the_shared_id(self):
        self.assertIn("Voyage id: 17", self.report("17,Example\n", "17,Other\n"))
        self.assertNotIn("Check failed!", self.report("17,Example\n", "17,Example\n"))
