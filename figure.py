"""Generate the README figure from the cost model using only the standard library."""

from pathlib import Path

from economics import Case, SITES


def chart():
    navy, teal, rust, gray = "#102e45", "#006f70", "#b2461c", "#465d70"
    left, right = 100, 750
    top, bottom = 102, 412
    site = SITES["reference"]

    def x(percent):
        return left + (right - left) * percent / 8

    def y(cost):
        return bottom - (bottom - top) * (cost - 3) / .8

    def cost(launch, percent):
        return Case(launch=launch, loss=percent / 100).evaluate(site)["space"]

    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="520" '
        'viewBox="0 0 1000 520" role="img" aria-labelledby="title desc">',
        '<title id="title">Loss of computing capacity and the cost of inference</title>',
        '<desc id="desc">For a five-year satellite, launch at $100 per kg with '
        '3% annual loss costs about as much per useful hour as $200 per kg with '
        'zero loss. Both exceed the reference ground cost.</desc>',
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
    return "\n".join(parts + ["</g>", "</svg>", ""])


if __name__ == "__main__":
    Path(__file__).with_name("cost.svg").write_text(chart(), encoding="utf-8")
