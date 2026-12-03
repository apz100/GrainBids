from __future__ import annotations

import sys
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.services.market_canonicalization import (  # noqa: E402
    canonical_commodity_name,
    canonical_location_name,
    canonical_source_name,
    is_benchmark_location_label,
    region_source_names,
    source_scope,
)


class MarketCanonicalizationTests(unittest.TestCase):
    def test_source_aliases(self) -> None:
        self.assertEqual(canonical_source_name("glg"), "Great Lakes Grain")
        self.assertEqual(canonical_source_name("LAC"), "London Agricultural Commodities")
        self.assertEqual(canonical_source_name("Hensall HDC"), "Hensall Co-operative")
        self.assertEqual(canonical_source_name("Snobelen"), "Snobelen Farms")
        self.assertEqual(canonical_source_name("Port of Prescott Grain Terminal"), "Port of Prescott")
        self.assertEqual(canonical_source_name("The Andersons"), "The Andersons")
        self.assertEqual(canonical_source_name("Ontario Daily File"), "Ontario Cash Bids")
        self.assertEqual(canonical_source_name("Eastern Ontario Daily File"), "Eastern Ontario Cash Bids")

    def test_location_normalizes_any_branch(self) -> None:
        self.assertEqual(canonical_location_name("Any Wanstead Branch"), "Wanstead Branch")
        self.assertEqual(canonical_location_name("Any   Wanstead   Branch"), "Wanstead Branch")

    def test_location_strips_trailing_commodity(self) -> None:
        self.assertEqual(canonical_location_name("Blenheim Corn"), "Blenheim")
        self.assertEqual(canonical_location_name("Brinston Soybeans"), "Brinston")

    def test_location_user_display_overrides(self) -> None:
        self.assertEqual(canonical_location_name("Prescott Transfer"), "Prescott")
        self.assertEqual(canonical_location_name("Ingredion Cardinal"), "Cardinal")
        self.assertEqual(canonical_location_name("Johnstown Ethanol"), "Johnstown")
        self.assertEqual(canonical_location_name("Embrun Elevator"), "Embrun")
        self.assertEqual(canonical_location_name("Embrun Co-op"), "Embrun")

    def test_benchmark_location_labels(self) -> None:
        for label in (
            "Benchmark",
            "Avg",
            "Average",
            "F.O.B.",
            "County",
            "Cty",
            "U.S. Rep",
            "Regional Price",
            "Price Index",
        ):
            self.assertTrue(is_benchmark_location_label(label), msg=label)
        self.assertFalse(is_benchmark_location_label("Mitchell"))

    def test_trailing_average_overrides_physical_location_hints(self) -> None:
        for label in ("Essex County Grain Average", "Essex County Grain Avg."):
            with self.subTest(label=label):
                self.assertTrue(is_benchmark_location_label(label))

    def test_benchmark_location_labels_keep_physical_locations_false(self) -> None:
        for label in (
            None,
            "Embrun Elevator",
            "County Road Elevator",
            "Average Grain Elevator",
            "Prescott Transfer",
            "South Feed Mill",
            "Ayr Town",
            "Great Lakes Grain",
            "Mitchell GLG Corn",
        ):
            self.assertFalse(is_benchmark_location_label(label), msg=str(label))

    def test_commodity_aliases(self) -> None:
        self.assertEqual(canonical_commodity_name("soybean"), "Soybeans")
        self.assertEqual(canonical_commodity_name("corn"), "Corn")

    def test_source_scope_region_vs_company(self) -> None:
        self.assertEqual(source_scope("Ontario Cash Bids"), ("region", "Ontario"))
        self.assertEqual(source_scope("Ontario Daily File"), ("region", "Ontario"))
        self.assertEqual(source_scope("Eastern Ontario Daily File"), ("region", "Eastern Ontario"))
        self.assertEqual(source_scope("GLG"), ("company", "Great Lakes Grain"))

    def test_region_source_names(self) -> None:
        self.assertEqual(region_source_names("Ontario"), ("Ontario Cash Bids",))
        self.assertEqual(region_source_names("Eastern Ontario"), ("Eastern Ontario Cash Bids",))
        self.assertEqual(region_source_names("Unknown Region"), ())


if __name__ == "__main__":
    unittest.main()
