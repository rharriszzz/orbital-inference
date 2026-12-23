"""Supply the static article calculators with output from the numerical models."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from economics import Case, SITES, factor
from manufacturing import Run
from observation_power import compare
from power import Satellite


def production():
    case = Case()
    life = factor(case.years, case.rate)
    runs = {}
    for n in (10_000, 13_888, 100_000, 250_000, 500_000, 1_000_000):
        runs[n] = {}
        for start in (1_000, 13_888, 100_000, 1_000_000):
            samples = []
            for i in range(81):
                run = Run(units=n, start=start, reduction=i/200)
                samples.append([round(run.components(False), 4), round(run.components(), 4)])
            runs[n][start] = samples
    return dict(runs=runs, mass=case.mass, hours=case.gpus*8760*case.utilization*life,
                fixed=case.computer + case.orbital_ops*life,
                ground={kw: Case(ground_capacity_kw=kw).evaluate(SITES["reference"])["ground"]
                        for kw in (175, 250)})


def missions():
    rows = []
    base = Satellite()
    load = base.it_kw + base.auxiliary_kw
    for name, height, tilt, hour in (
            ("575 km · dawn–dusk", 575, 97.7, 18),
            ("693 km · dawn–dusk", 693, 98.18, 18),
            ("575 km · morning", 575, 97.7, 22.5),
            ("786 km · morning", 786, 98.62, 22.5),
            ("Geostationary", 35786, 0, None)):
        result = compare(height, tilt, hour, 0, geo=hour is None)
        heat_limit = base.area_m2 * base.rejection_wm2 / 1000 * load / result["heat_kw"]
        rows.append([name, result["solar_kw"]/load, result["battery_kwh"]/load, heat_limit])
    return rows


def interactive(page):
    data = {"scale.html": production, "missions.html": missions}[page]()
    template = (HERE / page).read_text(encoding="utf-8")
    return template.replace("/* MODEL */", json.dumps(data, separators=(",", ":")))
