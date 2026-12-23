"""Independent checks of the worked examples, boundaries and SVGs."""

import unittest
from dataclasses import replace
from math import asin, pi
from pathlib import Path
from xml.etree import ElementTree

from figure import bandwidth, sunlight
from power import RADIUS, Satellite, blackbody, eclipse_fraction, upgrade_budgets
from workloads import Training, cost_with_pauses, max_pause, request_mbps


class PowerTests(unittest.TestCase):
    def test_shadow_geometry(self):
        cutoff = asin(RADIUS / (RADIUS + 575))
        self.assertAlmostEqual(eclipse_fraction(575, 0), cutoff / pi)
        self.assertEqual(eclipse_fraction(575, cutoff + .001), 0)
        self.assertEqual(eclipse_fraction(575, pi / 2), 0)
        sat = Satellite()
        self.assertAlmostEqual(sat.period_minutes, 96.17, places=2)
        self.assertAlmostEqual(sat.balance()["eclipse_minutes"], 21.18, places=2)
        self.assertEqual(sat.balance(pi)["shadow"], 0)
        self.assertEqual(sat.balance(pi)["required_solar_kw"], 190)

    def test_energy_conserved_through_storage(self):
        sat = Satellite()
        row = sat.balance()
        sun_hours = (sat.period_minutes - row["eclipse_minutes"]) / 60
        self.assertAlmostEqual(row["battery_kwh"], 67.08, places=2)
        self.assertAlmostEqual((row["required_solar_kw"] - 190) * sun_hours * .9,
                               row["battery_kwh"])
        self.assertAlmostEqual(row["required_heat_kw"] * sun_hours + row["battery_kwh"],
                               row["required_solar_kw"] * sun_hours)
        ideal = replace(sat, auxiliary_kw=0, efficiency=1).balance()
        self.assertAlmostEqual(ideal["required_solar_kw"], 224.43, places=2)
        self.assertEqual(ideal["required_heat_kw"], 175)

    def test_faces_and_absorbed_heat(self):
        self.assertAlmostEqual(blackbody(50), 618.34, places=2)
        sat = Satellite()
        for c, net, area in [(50, 913, 215), (60, 1057, 185), (70, 1215, 161),
                             (75, 1300, 151), (80, 1388, 141)]:
            panel = replace(sat, panel_c=c)
            self.assertEqual(round(panel.rejection_wm2), net)
            self.assertEqual(round(196000 / panel.rejection_wm2), area)
        for faces, expected in [(1, 135.6), (2, 70.6)]:
            panel = replace(sat, faces=faces)
            temp = panel.balance()["required_c"]
            self.assertAlmostEqual(temp, expected, places=1)
            self.assertAlmostEqual(replace(panel, panel_c=temp).balance()["rejection_kw"],
                                   panel.balance()["required_heat_kw"])

    def test_limiting_subsystem(self):
        sat = Satellite()
        self.assertAlmostEqual(sat.balance()["it_kw"], 144.834, places=3)
        self.assertEqual(replace(sat, solar_kw=250).balance()["it_kw"], 175)
        self.assertLess(replace(sat, solar_kw=420, panel_c=60).balance()["it_kw"], 150)
        self.assertFalse(replace(sat, solar_kw=10).balance()["auxiliary_met"])

    def test_seasonal_average_and_upgrade_budgets(self):
        sat = Satellite()
        year = sat.year()
        self.assertAlmostEqual(year["it_fraction"], .968985, places=6)
        self.assertAlmostEqual(year["it_fraction"], sat.year(14600)["it_fraction"], places=5)
        self.assertEqual(round(year["shortfall_days"]), 89)
        budget = upgrade_budgets(year["it_fraction"])
        self.assertAlmostEqual(budget["hourly"], 3.357, places=3)
        self.assertEqual(round(budget["vs_curtailed"]), 199172)
        self.assertEqual(round(budget["vs_ground"]), 160757)
        self.assertEqual(upgrade_budgets(1)["vs_curtailed"], 0)

    def test_invalid_inputs(self):
        for values in (dict(faces=3), dict(emissivity=0), dict(efficiency=1.1),
                       dict(area_m2=-1), dict(panel_c=-300), dict(solar_kw=float("nan"))):
            with self.assertRaises(ValueError):
                Satellite(**values)


class WorkloadTests(unittest.TestCase):
    def test_request_payload(self):
        self.assertEqual(request_mbps(100, 8), 6.4)
        self.assertEqual(request_mbps(100, 4), 3.2)

    def test_refresh_and_price(self):
        seconds = Training().refresh_s(100)
        self.assertEqual(seconds, 11.2)
        self.assertAlmostEqual(max_pause(250, 600), 15.11, places=2)
        self.assertLess(max_pause(175, 600), 0)
        self.assertAlmostEqual(cost_with_pauses(seconds, 600), 3.32, places=2)
        self.assertAlmostEqual(cost_with_pauses(seconds, 60), 4, places=2)
        interval = seconds / max_pause(250, 1)
        self.assertEqual(round(interval), 445)
        self.assertAlmostEqual(cost_with_pauses(seconds, interval), 3.337325, places=6)
        with self.assertRaises(ValueError):
            cost_with_pauses(60, 60)

    def test_ring_traffic_and_compute(self):
        ring = Training()
        self.assertAlmostEqual(ring.sent_gb, 278.6)
        self.assertAlmostEqual(ring.compute_s, 6 * 70e9 * 20000 / 36e15)
        self.assertAlmostEqual(ring.step(1)["send_s"], 2.2288)
        self.assertAlmostEqual(ring.step(10)["serial_fraction"], .51146, places=5)
        self.assertAlmostEqual(ring.step(1)["ideal_fraction"], .10469, places=5)
        self.assertAlmostEqual(ring.equal_time_tbps, 9.552)
        self.assertAlmostEqual(replace(ring, million_tokens=8).equal_time_tbps, 4.776)
        self.assertEqual(replace(ring, replicas=2).sent_gb, ring.model_gb)

    def test_equal_time_boundary(self):
        ring = Training()
        at_limit = ring.step(ring.equal_time_tbps)
        self.assertAlmostEqual(at_limit["serial_fraction"], .5)
        self.assertAlmostEqual(at_limit["ideal_fraction"], 1)
        with self.assertRaises(ValueError):
            ring.step(0)
        with self.assertRaises(ValueError):
            Training(replicas=1)


class FigureTests(unittest.TestCase):
    def test_article_charts(self):
        for filename, generator in (("sunlight.svg", sunlight), ("bandwidth.svg", bandwidth)):
            svg = Path(__file__).with_name(filename).read_text(encoding="utf-8")
            self.assertEqual(ElementTree.fromstring(svg).tag, "{http://www.w3.org/2000/svg}svg")
            self.assertEqual(svg, generator())
