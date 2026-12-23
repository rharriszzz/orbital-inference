"""Reproduce the numerical comparisons in REFERENCES.md with Python 3.

Lyu et al., MICRO 2026, Table IV, optimistic column. Dollar figures are
scenario inputs. Area is counted by two-sided panel footprint throughout.
"""

from economics import Case, SITES
from hardware import Design, SELECTIVE, Study, panel_area


def power_and_cooling(panel_c=60):
    """Component dollars and cooling mass per square metre of panel footprint."""
    solar = 250_000 * 2  # delivered watts x dollars per watt
    panel = 2_000        # dollars per square metre
    kg = 2               # panel kg per square metre
    loop_kg = 1.1 * kg   # additional loop kg per square metre
    loop = loop_kg * 1_000
    combined = panel + loop
    mass = kg + loop_kg
    return dict(solar=solar, panel=panel, loop=loop, mass=mass,
                total=solar + panel_area(panel_c)*combined)


def main():
    case = Case()
    parts = power_and_cooling()
    solar, panel, loop, mass = (parts[k] for k in ("solar", "panel", "loop", "mass"))
    combined = panel + loop
    print("Power and cooling, with the launch bill kept separate")
    print("Panel °C   Area m²  Solar $  Panel $   Loop $   Total $  Build left $")
    for temp in (60, 75, 80):
        area = panel_area(temp)
        subtotal = power_and_cooling(temp)["total"]
        print(f"{temp:8} {area:9.2f} {solar:8,.0f} {panel*area:8,.0f} "
              f"{loop*area:8,.0f} {subtotal:9,.0f} {case.build-subtotal:13,.0f}")
    print(f"Mass check against Table V, 151 m² x {mass:.1f} kg/m² = {151*mass:.1f} kg")
    print(f"Cooling and solar tie at {solar/combined:.1f} m²")
    print(f"At 60°C the panel and solar array alone cost ${solar+panel*panel_area(60):,.0f}")

    print("Ground kW   Max build at $200/kg     Max launch at 19 / 34 / 59 kg per IT kW")
    for power in (175, 250):
        def limits(kg_per_kw):
            return Case(ground_capacity_kw=power, mass=case.mw*1000*kg_per_kw).evaluate(
                SITES["reference"])
        print(f"{power:9} {limits(19)['build_limit']:22,.0f}",
              *(f"{limits(m)['launch_limit']:11.2f}" for m in (19, 34, 59)))

    # A separate marginal test uses Part 4's original total mission price.
    # No Table IV costs are added to that price.
    study = Study()
    custom = Design()
    area_saved = panel_area(60) - panel_area(80)
    threshold = (study.cost + custom.premium -
                 study.rate(SELECTIVE)*study.hours(custom)) / area_saved
    print(f"Part 4 area saved {area_saved:.2f} m², tie at ${threshold:,.2f}/m²")
    print(f"Selective price ${study.rate(SELECTIVE):.4f}/h")
    for saving in (study.per_m2, combined, threshold, combined + mass * case.launch):
        hourly = Study(per_m2=saving).rate(custom)
        print(f"Custom at ${saving:,.2f}/m² -> ${hourly:.4f}/h")
    print(f"Fraction of the most optimistic saving needed: "
          f"{threshold/(combined+mass*case.launch):.2%}")
    print(f"HBM2 example, shorter refresh cycle: {1-0.64/1.022:.2%}")
    assert abs(Study(per_m2=threshold).rate(custom) - study.rate(SELECTIVE)) < 1e-9
    assert abs(Study().rate(custom) - 3.4310) < 0.00005
    assert abs(mass*151 - 632) / 632 < 0.01


if __name__ == "__main__":
    main()
