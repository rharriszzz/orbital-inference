"""Rebuild all three figures from the models with the standard library."""

from math import log10, pi
from pathlib import Path

from economics import Case, SITES
from power import Satellite
from workloads import Training

navy, teal, rust, gray = "#102e45", "#006f70", "#b2461c", "#465d70"


def canvas(title, description):
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="520" '
        'viewBox="0 0 1000 520" role="img" aria-labelledby="title desc">',
        f'<title id="title">{title}</title>',
        f'<desc id="desc">{description}</desc>',
        '<rect width="1000" height="520" rx="14" fill="#f7fafb"/>',
        '<g font-family="DejaVu Sans, sans-serif">',
    ]

    def label(u, v, text, color=gray, size=17, bold=False, anchor="start"):
        weight = 700 if bold else 400
        parts.append(f'<text x="{u:.2f}" y="{v:.2f}" font-size="{size}" fill="{color}" '
                     f'font-weight="{weight}" text-anchor="{anchor}">{text}</text>')

    def line(a, b, c, d, color, width=1, dash="none"):
        parts.append(f'<path d="M{a:.2f} {b:.2f} L{c:.2f} {d:.2f}" stroke="{color}" '
                     f'stroke-width="{width}" stroke-dasharray="{dash}"/>')

    return parts, label, line


def finish(parts):
    return "\n".join(parts + ["</g>", "</svg>", ""])


def chart():
    parts, label, line = canvas(
        "Loss of computing capacity and the cost of inference",
        "For a five-year satellite, launch at $100 per kg with "
        "3% annual loss costs about as much per useful hour as $200 per kg with "
        "zero loss. Both exceed the reference ground cost.")
    left, right = 100, 750
    top, bottom = 102, 412
    site = SITES["reference"]

    def x(percent):
        return left + (right - left) * percent / 8

    def y(cost):
        return bottom - (bottom - top) * (cost - 3) / .8

    def cost(launch, percent):
        return Case(launch=launch, loss=percent / 100).evaluate(site)["space"]

    label(36, 43, "What does one useful GPU-hour cost?", navy, 28, True)
    label(36, 73, "Five years of service   /   80% utilization   /   3,325 kg delivered to orbit", size=17)
    for i in range(5):
        tick = 3 + i / 5
        line(left, y(tick), right, y(tick), "#cedce2")
        label(left - 14, y(tick) + 6, f"${tick:.2f}", anchor="end")
    for i in range(9):
        line(x(i), bottom, x(i), bottom + 6, "#8ba1ae")
        label(x(i), bottom + 30, f"{i}%", anchor="middle")
    label((left+right)/2, 486, "Permanent loss of remaining orbital capacity each year",
          navy, 18, True, "middle")

    ground = Case().evaluate(site)["ground"]
    line(left, y(ground), right, y(ground), gray, 2, "8 6")
    label(right + 20, y(ground) - 2, "Earth", gray, 18, True)
    label(right + 20, y(ground) + 21, f"${ground:.2f} per hour")
    for launch, color, tick in ((200, rust, 0), (100, teal, 3)):
        points = " ".join(f"{x(i/10):.2f},{y(cost(launch, i/10)):.2f}" for i in range(81))
        parts.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="4"/>')
        label(right + 20, y(cost(launch, 8)) + 6, f"Launch ${launch}/kg", color, 18, True)
        u, v = x(tick), y(cost(launch, tick))
        line(u, v, u, bottom, color, 1.5, "4 5")
        parts.append(f'<circle cx="{u:.2f}" cy="{v:.2f}" r="7" fill="{color}" '
                     'stroke="#fff" stroke-width="2"/>')
        label(u - 2, v - 18, f"${cost(launch, tick):.3f}", color, 18, True, "middle")
    return finish(parts)


def sunlight():
    sat = Satellite()
    parts, label, line = canvas(
        "How large must the solar array be?",
        "Seasonal eclipses increase the required sunlit power from 190 to nearly 250 kW.")

    def x(day):
        return 530 + day * 2.25

    def y(kw):
        return 410 - (kw - 180) * 3.75

    def required(day):
        return sat.balance(2 * pi * day / 365.25)["required_solar_kw"]

    label(36, 43, "How large must the solar array be?", navy, 28, True)
    label(36, 73, "175 kW of computing   /   15 kW of other loads   /   90% storage efficiency")
    for tick in range(180, 261, 20):
        line(x(-180), y(tick), x(180), y(tick), "#cedce2")
        label(x(-180) - 15, y(tick) + 6, f"{tick} kW", anchor="end")
    for day in range(-180, 181, 60):
        line(x(day), 410, x(day), 416, gray)
        label(x(day), 441, f"{day}", anchor="middle")
    label(530, 486, "Days from the solstice with the longest eclipse", navy, 18, True, "middle")
    days = [i / 4 for i in range(-240, 241)]
    values = [(-180, required(-180))] + [(d, required(d)) for d in days] + [(180, required(180))]
    excess = " ".join(f"{x(d):.2f},{y(max(p, sat.solar_kw)):.2f}" for d, p in values)
    parts.append(f'<polygon points="{excess}" fill="#f9dfcf"/>')
    points = " ".join(f"{x(d):.2f},{y(p):.2f}" for d, p in values)
    parts.append(f'<polyline points="{points}" fill="none" stroke="{teal}" stroke-width="4"/>')
    line(x(-180), y(sat.solar_kw), x(180), y(sat.solar_kw), rust, 2, "9 5")
    label(136, y(sat.solar_kw) - 10, "210 kW available", rust, 18, True)
    label(136, y(190) - 10, "190 kW without eclipses", teal, 17, True)
    label(530, y(required(0)) - 14, f"{required(0):.1f} kW peak", teal, 18, True, "middle")
    label(530, 234, "Power", rust, 18, True, "middle")
    label(530, 257, "shortfall", rust, 18, True, "middle")
    return finish(parts)


def bandwidth():
    ring = Training()
    parts, label, line = canvas(
        "How much of the step is spent computing?",
        "At 10 Tb/s the processors compute for 51% of a step with no overlap. "
        "Perfect overlap could hide the transfer.")

    def x(rate):
        return 110 + 205 * (1 + log10(rate))

    def y(fraction):
        return 410 - 290 * fraction

    label(36, 43, "How much of a training step is spent computing?", navy, 28, True)
    label(36, 73, "200 replicas   /   70 billion parameters   /   4 million tokens per update")
    for i in range(5):
        v = y(i / 4)
        line(x(.1), v, x(1000), v, "#cedce2")
        label(x(.1) - 14, v + 6, f"{i * 25}%", anchor="end")
    for rate in (.1, 1, 10, 100, 1000):
        line(x(rate), 410, x(rate), 416, gray)
        label(x(rate), 441, f"{rate:,}", anchor="middle")
    label(520, 486, "Usable outbound Tb/s per satellite  ·  each tick is 10× faster",
          navy, 18, True, "middle")
    crossing = ring.equal_time_tbps
    line(x(crossing), 120, x(crossing), 410, gray, 1.5, "4 5")
    rates = sorted([10**(i / 50) for i in range(-50, 151)] + [crossing])
    for key, color, dash in (("serial_fraction", rust, "none"), ("ideal_fraction", teal, "9 5")):
        points = " ".join(f"{x(r):.2f},{y(ring.step(r)[key]):.2f}" for r in rates)
        parts.append(f'<polyline points="{points}" fill="none" stroke="{color}" '
                     f'stroke-width="4" stroke-dasharray="{dash}"/>')
    label(540, 106, "Perfect overlap", teal, 18, True)
    label(639, 213, "No overlap", rust, 18, True)
    label(485, 152, "Transfer time equals", gray, 17, True, "end")
    label(485, 176, f"compute time at {crossing:.2f} Tb/s", gray, 17, True, "end")
    return finish(parts)


if __name__ == "__main__":
    for name, draw in (("cost", chart), ("sunlight", sunlight), ("bandwidth", bandwidth)):
        Path(__file__).with_name(name + ".svg").write_text(draw(), encoding="utf-8")
