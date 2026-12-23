"""Numerical checks for the article and its generated figure."""

import unittest
from dataclasses import replace
from pathlib import Path
from xml.etree import ElementTree

from economics import Case, SITES, factor
from figure import chart


class CostTests(unittest.TestCase):
    site = SITES["reference"]

    def test_discount_timing(self):
        self.assertEqual(factor(5, 0), 5)
        self.assertAlmostEqual(factor(5, .10, 0), 1 / 1.1)
        self.assertAlmostEqual(factor(5, .10, .97), (1 - (.97 / 1.1)**5) / (1.1 - .97))

    def test_reference_costs_by_hand(self):
        equipment_factor = (1 - 1.1**-5) / .10
        building_factor = (1 - 1.1**-15) / .10
        annual = (4_375_000 / equipment_factor + 1_977_500 / building_factor
                  + 123_406.50 + 35_000)
        result = Case().evaluate(self.site)
        self.assertAlmostEqual(result["ground"], annual / 504_576)
        self.assertAlmostEqual(result["space"], (6_090_000 / equipment_factor + 35_000) / 504_576)

    def test_launch_savings_and_lost_hours(self):
        cost_saving = 332_500 / (6_090_000 + 35_000 * factor(5, .1))
        lost_hours = 1 - factor(5, .1, .97) / factor(5, .1)
        self.assertEqual(round(100 * cost_saving, 2), 5.34)
        self.assertEqual(round(100 * lost_hours, 2), 5.28)
        base = Case().evaluate(self.site)
        cheaper = Case(launch=100, loss=.03).evaluate(self.site)
        self.assertEqual(round(base["space"], 3), 3.253)
        self.assertEqual(round(cheaper["space"], 3), 3.251)
        self.assertAlmostEqual(cheaper["space"] / base["space"],
                               (1 - cost_saving) / (1 - lost_hours))

    def test_article_table(self):
        for capacity, ground, limits in [(175, 3.12, [121, 27, -63]), (250, 3.34, [248, 147, 51])]:
            for loss, limit in zip([0, .03, .06], limits):
                with self.subTest(capacity=capacity, loss=loss):
                    case = Case(ground_capacity_kw=capacity, loss=loss)
                    result = case.evaluate(self.site)
                    self.assertEqual(round(result["ground"], 2), ground)
                    self.assertEqual(round(result["launch_limit"]), limit)
                    if limit >= 0:
                        parity = replace(case, launch=result["launch_limit"]).evaluate(self.site)
                        self.assertAlmostEqual(parity["flat_price_gap"], 0)
                    else:
                        free = replace(case, launch=0).evaluate(self.site)
                        self.assertGreater(free["space"], free["ground"])

    def test_ground_capacity_can_reverse_result(self):
        case = Case(launch=100, loss=.03)
        base = case.evaluate(self.site)
        peak = replace(case, ground_capacity_kw=250).evaluate(self.site)
        self.assertLess(base["ground"], base["space"])
        self.assertEqual(base["space"], peak["space"])
        self.assertLess(peak["space"], peak["ground"])
        with self.assertRaises(ValueError):
            replace(case, ground_capacity_kw=150).evaluate(self.site)

    def test_three_year_replacement(self):
        result = Case(years=3, ground_years=3).evaluate(self.site)
        self.assertEqual(round(result["space"], 2), 4.92)
        self.assertEqual(round(result["ground"], 2), 4.32)

    def test_profit_and_price_decline(self):
        for loss, expected in [(0, 471_913), (.06, -214_875)]:
            result = Case(loss=loss).evaluate(self.site)
            self.assertEqual(round(result["net_present_value"]), expected)
        case = Case(loss=.06, decline=.10)
        price = case.evaluate(self.site)["first_price"]
        self.assertEqual(round(price, 2), 4.29)
        self.assertAlmostEqual(replace(case, price=price).evaluate(self.site)["net_present_value"], 0)

    def test_build_limit_and_early_premium(self):
        case = Case(loss=.03)
        for site in SITES.values():
            result = case.evaluate(site)
            at_limit = replace(case, build=result["build_limit"]).evaluate(site)
            self.assertAlmostEqual(at_limit["flat_price_gap"], 0)
            value = replace(case, price=result["ground"]).evaluate(site)["net_present_value"]
            premium = result["early_premium"] * 504_576 / 1.1
            self.assertAlmostEqual(premium, max(0, -value))

    def test_figure_is_current(self):
        svg = Path(__file__).with_name("cost.svg").read_text(encoding="utf-8")
        self.assertEqual(ElementTree.fromstring(svg).tag, "{http://www.w3.org/2000/svg}svg")
        self.assertEqual(svg, chart())


if __name__ == "__main__":
    unittest.main()
