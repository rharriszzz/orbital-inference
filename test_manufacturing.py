"""Cross-check the cost model, production article, chart and observation note."""
from dataclasses import replace
from math import log, log2
from pathlib import Path
import unittest
from xml.etree import ElementTree

from check_papers import power_and_cooling
from economics import Case
from figure import scale
from manufacturing import Run
from observation_power import compare
from power import Satellite


class ManufacturingTests(unittest.TestCase):
    def test_prices_from_table_iv(self):
        for temperature, total in [(60, 1278432), (75, 1133350), (80, 1093175)]:
            prices = power_and_cooling(temperature)
            self.assertEqual(prices["solar"], 500000)
            self.assertEqual(prices["panel"] + prices["loop"], 4200)
            self.assertAlmostEqual(prices["mass"], 4.2)
            self.assertEqual(round(prices["total"]), total)

    def test_last_average_and_cost_per_hour(self):
        cases = [(0, 1278432, 1278432, 3.5295), (.05, 931605, 1004635, 3.3864),
                 (.10, 667349, 783788, 3.2709), (.15, 469020, 607231, 3.1786),
                 (.20, 322657, 467415, 3.1055)]
        for rate, end, mean, hourly in cases:
            with self.subTest(rate=rate):
                run = Run(reduction=rate)
                self.assertEqual(round(run.components(False)), end)
                self.assertEqual(round(run.components()), mean)
                self.assertEqual(round(run.economics()["space"], 4), hourly)
                self.assertLessEqual(run.components(False), run.components())
                self.assertLessEqual(run.components(), run.subtotal)

    def test_compare_integral_to_individual_units(self):
        for rate in (.05, .10, .15, .20):
            run = Run(reduction=rate)
            total = run.start + sum((1-rate)**log2(i/run.start)
                                    for i in range(run.start+1, run.units+1))
            exact = run.subtotal * total / run.units
            self.assertLess(abs(run.components() - exact), 1.0)

    def test_parity_thresholds_and_reversal(self):
        for kw, launch, loss, budget, pct in [
                (175, 200, 0, 788372, 19.17), (250, 200, 0, 1210757, 6.99),
                (175, 100, 0, 1120872, 9.08), (175, 200, .03, 473767, 38.26)]:
            case = Case(ground_capacity_kw=kw, launch=launch, loss=loss)
            limit = Run().economics(case)["build_limit"]
            self.assertEqual(round(limit), budget)
            rate = Run().required_reduction(limit)
            self.assertEqual(round(rate*100, 2), pct)
            tie = Run(reduction=rate).economics(case)
            self.assertAlmostEqual(tie["ground"], tie["space"])
        self.assertEqual(round(Run().economics()["launch_limit"], 2), 111.15)

    def test_floor_short_runs_and_development(self):
        self.assertEqual(Run(units=1000).components(), Run().subtotal)
        self.assertEqual(Run(fixed_share=1).components(), Run().subtotal)
        self.assertEqual(round(Run(fixed_share=.25).required_reduction(788372)*100, 2), 33.52)
        self.assertIsNone(Run(fixed_share=.25).required_reduction(473767))
        self.assertIsNone(Run(units=1000).required_reduction(1000000))
        self.assertEqual(Run().required_reduction(2000000), 0)
        self.assertAlmostEqual(Run(development=1e9).build() - Run().build(), 1000)
        run = Run(reduction=.50, units=27776)
        self.assertAlmostEqual(run.components(), run.subtotal * (1+log(2))/2)
        self.assertAlmostEqual(run.components(False), run.subtotal/2)

    def test_sales(self):
        for case, npv in [(Case(), 438124), (Case(utilization=.7), -398700),
                          (Case(decline=.1), -663916)]:
            result = Run().economics(case)
            self.assertEqual(round(result["net_present_value"]), npv)
            sold = result["first_price"] * case.utilization / case.price
            tie = Run().economics(replace(case, utilization=sold))
            self.assertAlmostEqual(tie["net_present_value"], 0)

    def test_inputs(self):
        for inputs in (dict(units=0), dict(start=-1), dict(units=1.5), dict(reduction=1),
                       dict(fixed_share=2), dict(other=-5), dict(subtotal=float("nan"))):
            with self.assertRaises(ValueError):
                Run(**inputs)

    def test_scale_chart(self):
        svg = scale()
        ElementTree.fromstring(svg)
        self.assertEqual(Path(__file__).with_name("scale.svg").read_text(encoding="utf-8"), svg)


class MissionTests(unittest.TestCase):
    def test_dawn_dusk_against_part_two(self):
        base = compare(575, 97.7, 18, 0)
        self.assertAlmostEqual(base["solar_kw"], Satellite().balance()["required_solar_kw"])
        self.assertEqual(base["annual_fraction"], 1)
        self.assertEqual(round(compare(575, 97.7, 18, 1)["compute_kw"], 1), 174.3)

    def test_orbits_and_displaced_work(self):
        for args, solar, battery, it in [
                ((693, 98.18, 18, 3.87), 245.1, 61.2, 175),
                ((575, 97.7, 22.5, 1), 312., 111.2, 137.),
                ((786, 98.62, 22.5, 1), 301.4, 109.6, 142.4),
                ((35786, 0, None, 1), 202.2, 229.2, 175)]:
            geo = args[2] is None
            result = compare(*args, geo=geo)
            self.assertEqual(round(result["solar_kw"], 1), solar)
            self.assertEqual(round(result["battery_kwh"], 1), battery)
            self.assertEqual(round(result["compute_kw"], 1), it)
            self.assertEqual(result["annual_fraction"] is None, geo)
        served = compare(575, 97.7, 22.5, 1)["annual_fraction"]
        self.assertEqual(round((1-served)*504576*3.5), 372886)
        with self.assertRaises(ValueError):
            compare(575, 97.7, 18, 5, array_kw=0)
