# Can a satellite keep a 175 kW computer running?

[1 · Cost per useful hour](README.md)  /  **2 · Power and cooling**  /  [3 · Training or inference?](WORKLOADS.md)  /  [4 · Space hardware](HARDWARE.md)  /  [5 · Manufacturing](SCALE.md)  /  [References](REFERENCES.md)

**Yes, on paper.** A 160 m² panel radiating from both sides at 75°C
can reject about **208 kW** in the example below. The hottest part of
the electrical cycle calls for **196 kW** of heat rejection. The catch
is on the other side of the spacecraft. To keep the computer running
and refill its battery on the worst day, the solar array needs to produce
**250 kW in sunlight**.

Those numbers describe one test case. [SpaceX lists 175 kW average and
250 kW peak compute power](https://www.spacex.com/spacexai/starmind).
[Published specifications have varied](https://www.supercomputing.news/emerging/nvidia-nvl72-starmind-spacex-ai1-spec-sheets-diverge).
Here we take the larger 160 m² radiator and examine what happens if the
[reported 210 kW solar rating](https://frankrayal.com/2026/12/02/orbital-data-centers-feasibility/)
covers both wings together. If each wing supplies 210 kW, the power
shortfall disappears. The 250 kW **solar** result above happens to match
the advertised **computer** peak. They mean different things.

## What does a square metre of radiator mean?

[Scott Manley starts with a 20 kW computer](https://www.youtube.com/watch?v=FlQYU3m1e80&t=145s).
At 20°C, one ideal square metre emits about 419 W. That gives roughly
48 m² of emitting surface. Expose both sides of a thin plate to empty
space and the plate itself needs only 24 m².

That distinction helps interpret [Starcloud CEO Philip Johnston's estimate
of 800 W/m² at 50°C](https://www.youtube.com/watch?v=94b6i5jI1nE&t=320s).
An ideal black surface at that temperature emits at most **618 W/m² per
face** into cold space. But per square metre of two-sided panel, even
after losses, 800 W is plausible. The area convention matters.

For a worked example, use infrared emissivity 0.90 on each face. Assume
the panel is edge-on to the Sun and absorbs a total of 200 W/m²
from its surroundings. One way to get that allowance is 200 W/m²
of incident Earth infrared times 0.90, plus 200 W/m² of reflected sunlight
times 0.10. Those are illustrative inputs summed across the faces.
[NASA explains why the two bands get different coefficients](https://www.nasa.gov/smallsat-institute/sst-soa/thermal-control/).

```text
Net watts per m² of panel = faces × 0.90 × 5.670374419×10⁻⁸ × (°C + 273.15)⁴ − 200
```

| Effective panel temperature | Two-sided net W/m² | Heat rejected by 160 m² | Panel needed for 196 kW |
| ---: | ---: | ---: | ---: |
| 50°C | 913 | 146 kW | 215 m² |
| 60°C | 1,057 | 169 kW | 185 m² |
| 70°C | 1,215 | 194 kW | 161 m² |
| 75°C | 1,300 | 208 kW | 151 m² |
| 80°C | 1,388 | 222 kW | 141 m² |

With 160 m² of footprint, the required panel temperature is **70.6°C**.
If 160 m² counts all emitting surface, a single 160 m² face with the same
total external heating would need **135.6°C**. Ask for a drawing that
labels the active faces before concluding the design works.

The panel temperature is also different from the chip temperature.
[NVIDIA describes a pumped loop](https://developer.nvidia.com/blog/nvidia-space-computing-platform-expands-computing-in-orbit-and-accelerates-geospatial-agents)
that moves heat from cold plates to radiators. Heat has to travel down a
temperature gradient along that path. A decisive test would measure
chip temperatures, flow, pump power and the panel temperature distribution
at full load.

[An engineering study that explicitly counts both faces](REFERENCES.md#hotter-computers)
helps compare radiator specifications. For a purchasing decision,
[separate the panel from the pumps and plumbing](REFERENCES.md#power-and-cooling-costs).

## Why the battery needs a larger array

Try a circular 575 km dawn–dusk orbit at 97.7° inclination, within
[one authorized altitude band, page 2](https://eu-assets.contentstack.com/v3/assets/blt23eb5bbc4124baa6/bltf4cdf2af47159e12/6b071c5f5506bb38bca5b0ec/FCC_report_and_order_on_SpaceX_Starmind_AI_constellation_11-25-2026.pdf#page=2).
Earth's tilt brings the spacecraft into shadow for part of the year.
[ICEF illustrates the seasonal effect for a nearby orbit, figure 1.1-2](https://icef.go.jp/wp-content/themes/icef_new/pdf/roadmap/2026/ICEF%20Space-Based%20Data%20Centers%20Roadmap%20Nov%202026.pdf#page=33).

![The array needs 190 kW outside eclipse season and peaks near 250 kW. A 210 kW array falls short for about 89 days.](sunlight.svg)

On the worst orbit, **21.18 minutes of darkness** leave 74.99 minutes of
sunlight. A 175 kW computer plus 15 kW of pumps and other equipment
draws 190 kW. The battery must deliver **67.1 kWh** in darkness. At 90%
round-trip efficiency, putting that energy back takes **74.5 kWh**.
Spread over the sunlit interval, that adds 59.6 kW to the running load.
About 6.0 kW of that becomes heat if all storage losses occur during
charging. That is where the 196 kW thermal requirement comes from.

Even perfect storage and zero auxiliary load would take 224.4 kW in
sunlight to sustain 175 kW that day. A larger battery can bridge a
longer eclipse, but daily operation still needs enough energy to refill it.

## Would it pay to build the extra array?

One option is to turn down the computer. With 210 kW total generation the
array falls short for about 89 days. With a 75°C panel limit, the satellite
can sustain **144.8 kW** on the worst orbit and
**96.9%** of the target computing energy over a year. If sales fall in
proportion, [the original example](README.md) rises from \$3.253 to
\$3.357 per useful hour. That puts it just above the \$3.337 ground case
that reserves peak capacity. Flexible jobs could absorb part of the loss.

Restoring all those hours would justify up to **\$199,000** in extra
discounted cost to match the smaller satellite's unit cost. To beat
the peak-capacity ground alternative, the tighter limit is **\$161,000**,
including launch of the extra mass. The original satellite already costs
more than the ground case that shares capacity.

At 250 W/m² of solar output, the full-load design takes about 999 m² of
array against 160 m² of radiator. **Which costs more?** The two systems
tie if cooling costs 6.24 times as much per panel square metre as power
costs per array square metre. Include storage, pumps, deployment and
launch in their respective budgets. Area alone cannot tell us the winner.

<details>
<summary>Orbit geometry, assumptions and reproducible calculations</summary>

The [calculator](power.py) samples 3,650 equally spaced solar longitudes.
It assumes a spherical Earth, cylindrical shadow, an orbit plane following
the dawn–dusk line, perfectly tracking arrays, sufficient usable battery
capacity, and a steady computing load within each orbit capped at 175 kW.
There is no seasonal storage. The worst Sun elevation above the orbital
plane is 90° − 7.7° − 23.44° = 58.86°. The shadow cutoff is 66.5°.

```text
R = 6,378.137 km              a = R + altitude
period = 2π √(a³ / 398600.4418) seconds
f = acos(√(1 − (R/a)²) / cos(Sun elevation)) / π
    or zero if the argument reaches or exceeds one
u = f / (1 − f)              η = round-trip efficiency
sunlit power = total load × (1 + u/η)
sunlit heat  = total load × (1 + u × (1/η − 1))
```

The tighter limit on load wins each orbit. The calculation assigns all
electrical heat to the radiator. Absorbed heat is fixed even in shadow.
Actual orientation, obstruction, thermal storage, temperature gradients,
degradation and battery reserve margins need separate engineering checks.
The array powers the loads at its stated output after conversion. The
model assumes the array rejects its own unused solar heat separately.

The upgrade budgets use the original five-year economics with no permanent
loss. Multiply total discounted cost by `1 / 0.968985 − 1` for the first
budget. The second is the maximum build cost for the 250 kW ground case
less the original \$1.05 million build. Neither calculation prices new hardware.

```sh
python3 power.py
python3 power.py --auxiliary-kw 0 --efficiency 1
python3 power.py --faces 1
python3 power.py --solar-kw 250 --panel-c 70
python3 power.py --solar-kw 420 --panel-c 60
python3 economics.py --ground-capacity-kw 250
```

</details>

What if the satellite also carries an imager? [Compare six observation
and orbit choices](MISSIONS.md), including the power penalty of moving
the same computer to a morning pass.

**Next** · [Which AI jobs would actually benefit from orbit?](WORKLOADS.md)
