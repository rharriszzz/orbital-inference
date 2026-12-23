"""Compare observation orbits using the geometry and limits in Part 2."""
from math import asin, cos, pi, radians, sin

from power import Satellite, eclipse_fraction


def compare(height, inclination, ascending_hour, payload_kw, array_kw=250,
            samples=3650, geo=False):
    """Return worst-case sizes and steady computing power, in minutes, kWh and kW."""
    if geo:
        period = 1436.07
        eclipses = [72 / period]  # NOAA GOES worst day, no annual extrapolation
    else:
        period = Satellite(altitude_km=height).period_minutes
        i = radians(inclination)
        hour = radians(15 * (ascending_hour - 12))
        eclipses = []
        for k in range(samples):
            dec = asin(sin(radians(23.44)) * cos(2*pi*k/samples))
            beta = asin(sin(i)*cos(dec)*sin(hour) + cos(i)*sin(dec))
            eclipses.append(eclipse_fraction(height, beta))
    ref = Satellite()
    aux = ref.auxiliary_kw + payload_kw
    load = ref.it_kw + aux
    eta = ref.efficiency
    cooling = ref.area_m2 * ref.rejection_wm2 / 1000

    def power_factor(f):
        return 1 + f / (1-f) / eta

    def heat_factor(f):
        return 1 + f / (1-f) * (1/eta - 1)

    def compute(f):
        possible = min(array_kw / power_factor(f), cooling / heat_factor(f))
        if possible < aux:
            raise ValueError("Insufficient resources even with the computer off")
        return min(ref.it_kw, possible - aux)

    f = max(eclipses)
    return dict(shadow_min=period*f, battery_kwh=period*f*load/60,
                solar_kw=load*power_factor(f), heat_kw=load*heat_factor(f),
                compute_kw=compute(f), annual_fraction=None if geo else
                sum(map(compute, eclipses)) / (samples*ref.it_kw))


if __name__ == "__main__":
    scenarios = {
        "Original": compare(575, 97.7, 18, 0),
        "Fire": compare(575, 97.7, 18, 1),
        "Radar ceiling": compare(693, 98.18, 18, 3.87),
        "Morning 575": compare(575, 97.7, 22.5, 1),
        "Morning 786": compare(786, 98.62, 22.5, 1),
        "GEO": compare(35786, 0, None, 1, geo=True),
    }
    reference = Satellite().balance()
    assert abs(scenarios["Original"]["solar_kw"] - reference["required_solar_kw"]) < 1e-6
    for label, result in scenarios.items():
        assert 0 < result["compute_kw"] <= 175
        assert result["heat_kw"] <= reference["rejection_kw"]
        print(label, {k: round(v, 5) for k, v in result.items() if v is not None})
    served = scenarios["Morning 575"]["annual_fraction"]
    print(f"Illustrative annual sales displaced at $3.50/hour: ${(1-served)*504576*3.5:,.0f}")
