from datetime import date
import unittest

from ifind_fundamentals.errors import FieldNotMappedError, QueryError
from ifind_fundamentals.fields import get_field_specs, validate_fields
from ifind_fundamentals.periods import parse_period, period_to_ifind_param


class FieldPeriodTests(unittest.TestCase):
    def test_validate_known_mapped_fields(self):
        fields = validate_fields(["revenue", "net_profit"], "financials")
        specs = get_field_specs(fields)

        self.assertEqual([spec.ifind_field for spec in specs], ["ths_or_stock", "ths_np_stock"])

    def test_unknown_field_is_rejected(self):
        with self.assertRaises(QueryError):
            validate_fields(["made_up_field"], "financials")

    def test_unconfirmed_field_code_is_rejected_for_live_query(self):
        validate_fields(["gross_profit"], "financials")

        with self.assertRaises(FieldNotMappedError):
            get_field_specs(["gross_profit"])

    def test_dataset_compatibility_is_enforced(self):
        with self.assertRaises(QueryError):
            validate_fields(["revenue"], "valuation")

    def test_parse_period_shortcuts_are_deterministic_with_today(self):
        today = date(2026, 5, 22)

        self.assertEqual(parse_period("latest_annual", today=today).periods, ["2025A"])
        self.assertEqual(
            parse_period("last_3_years", today=today).periods,
            ["2023A", "2024A", "2025A"],
        )
        self.assertEqual(
            parse_period("last_5_years", today=today).periods,
            ["2021A", "2022A", "2023A", "2024A", "2025A"],
        )

    def test_parse_custom_annual_range(self):
        parsed = parse_period("2021A:2023A")

        self.assertEqual(parsed.periods, ["2021A", "2022A", "2023A"])
        self.assertEqual(period_to_ifind_param("2023A"), "2023-12-31")

    def test_parse_custom_quarter_range(self):
        parsed = parse_period("2025Q4:2026Q1")

        self.assertEqual(parsed.periods, ["2025Q4", "2026Q1"])
        self.assertEqual(period_to_ifind_param("2026Q1"), "2026-03-31")

    def test_invalid_period_is_rejected(self):
        with self.assertRaises(QueryError):
            parse_period("FY2023")


if __name__ == "__main__":
    unittest.main()
