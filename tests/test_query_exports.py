from pathlib import Path
import tempfile
import unittest

import pandas as pd

from ifind_fundamentals.query import run_query


class FakeClient:
    def __init__(self):
        self.calls = []

    def query_basic_data(self, tickers, fields, params):
        self.calls.append((tickers, fields, params))
        return pd.DataFrame(
            [
                {
                    "thS_or_stock": 100.0,
                    "ths_np_stock": 20.0,
                }
            ]
        )


class QueryExportTests(unittest.TestCase):
    def test_run_query_writes_raw_and_clean_markdown(self):
        client = FakeClient()
        with tempfile.TemporaryDirectory() as tmpdir:
            clean_out = Path(tmpdir) / "clean.md"

            result = run_query(
                companies=[],
                tickers=["600519.SH"],
                dataset="financials",
                fields=["revenue", "net_profit"],
                period="2024A",
                output_format="markdown",
                out=clean_out,
                client=client,
            )

            self.assertEqual(result["clean_paths"], [clean_out])
            self.assertTrue(clean_out.exists())
            text = clean_out.read_text(encoding="utf-8")
            self.assertIn("600519.SH", text)
            self.assertIn("revenue", text)
            self.assertIn("net_profit", text)
            self.assertIn("100.0", text)
            self.assertEqual(
                client.calls,
                [(["600519.SH"], ["ths_or_stock", "ths_np_stock"], "2024-12-31")],
            )

            raw_path = Path(result["raw_paths"][0])
            self.assertTrue(raw_path.exists())
            self.assertEqual(raw_path.suffix, ".json")
            _cleanup_raw_outputs(result)

    def test_run_query_supports_alias_resolution(self):
        client = FakeClient()
        with tempfile.TemporaryDirectory() as tmpdir:
            result = run_query(
                companies=["贵州茅台"],
                tickers=[],
                dataset="financials",
                fields=["revenue"],
                period="2024A",
                output_format="json",
                out=Path(tmpdir) / "clean.json",
                client=client,
            )

        self.assertEqual(result["resolved"][0]["ticker"], "600519.SH")
        _cleanup_raw_outputs(result)

    def test_unmapped_requested_fields_are_warned_and_left_blank(self):
        client = FakeClient()
        with tempfile.TemporaryDirectory() as tmpdir:
            clean_out = Path(tmpdir) / "clean.md"
            result = run_query(
                companies=[],
                tickers=["600519.SH"],
                dataset="financials",
                fields=["revenue", "operating_cash_flow"],
                period="2024A",
                output_format="markdown",
                out=clean_out,
                client=client,
            )

            text = clean_out.read_text(encoding="utf-8")

        self.assertIn("not queried because their iFind codes are not confirmed", text)
        self.assertIn("operating_cash_flow", text)
        self.assertEqual(result["resolved"][0]["ticker"], "600519.SH")
        _cleanup_raw_outputs(result)


def _cleanup_raw_outputs(result):
    for raw_path in result.get("raw_paths", []):
        path = Path(raw_path)
        if path.exists():
            path.unlink()
        for parent in [path.parent, path.parent.parent]:
            try:
                parent.rmdir()
            except OSError:
                pass


if __name__ == "__main__":
    unittest.main()
