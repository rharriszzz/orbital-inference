# What if we build a million satellites?

[1 · Cost per useful hour](README.md)  /  [2 · Power and cooling](POWER.md)  /  [3 · Training or inference?](WORKLOADS.md)  /  [4 · Space hardware](HARDWARE.md)  /  **5 · Manufacturing**  /  [References](REFERENCES.md)

Ask a factory for two prices. What would it charge for the millionth satellite?
What would it charge for the entire order?

With a 10% reduction in power and cooling costs every time production doubles,
the last satellite in this example costs **\$967,000** to build, excluding
its computer and launch. The average costs **\$1,084,000**. Multiply the
last price by a million and you would understate procurement by **\$116 billion**.

That gap matters because [Part 1](README.md) allowed \$1.05 million.
The last satellite fits that allowance. The average exceeds it. There is a tougher test, too.
At \$200/kg launch, matching a ground operator that can share spare power
capacity leaves just **\$788,372** for the spacecraft. Under the assumptions
below, that would take a **19.2% cost reduction per doubling**.

![At 10% savings per doubling, the average spacecraft build ends at \$1.084 million, the last at \$967,000. The shared-capacity ground comparison allows \$788,372.](scale.svg)

## What quantity did Michigan price?

[Lyu and colleagues at the University of Michigan and EPFL, figures 5 and 6](https://crucible.eecs.umich.edu/data/papers/paper-30-orbital-ai-datacenter-an-architectural-analysis.pdf#page=7)
studied about **one million installed GPUs** over 20 years. The number of
spacecraft changes with the size of each computer.

| GPUs per spacecraft | Spacecraft in service | Installed GPUs |
| ---: | ---: | ---: |
| 72 | 13,888 | 999,936 |
| 512 | 1,953 | 999,936 |
| 1,000 | 1,000 | 1,000,000 |
| 5,000 | 200 | 1,000,000 |

The moderate case favors 512 GPUs per satellite. The optimistic case comes
close to a tie at 1,000 and 5,000. Replacements and servicing determine
how many complete vehicles the factory actually builds over 20 years.

**The study gives no production quantity for the solar array, radiator or
coolant loop prices.** In the [archived cost model](https://doi.org/10.5281/zenodo.22698121),
the optimistic \$25,000 GPU already anticipates volume buying or future
cost reductions. A \$30,000 laser terminal assumes at least 8,000 units.
The array and cooling prices are estimates held fixed within each scenario.

<details>
<summary>Where to find the quantities and prices in the archive</summary>

Open `artifact-v2.tar.gz` and look under `analysis/`.

* `cost_model/presets/sweeps/gpu_per_sat.yaml` lists the fleet configurations.
* `cost_model/presets/sensitivity_tiers.yaml` documents the optimistic prices and their basis.
* `space_tco_model.py`, section 12, multiplies watts, square metres and loop mass by the corresponding unit prices.

The [paper, pp. 6–8](https://crucible.eecs.umich.edu/data/papers/paper-30-orbital-ai-datacenter-an-architectural-analysis.pdf#page=6)
excludes nonrecurring engineering. Its detailed optimistic case uses \$500/kg
and reports a cost per GPU-kW-year. Here I borrow three component prices and
use the [series model](METHODS.md) to value useful output at \$200/kg.

</details>

## How big is the proposed order?

The [FCC’s Starmind order, pp. 2 and 5](https://eu-assets.contentstack.com/v3/assets/blt23eb5bbc4124baa6/bltf4cdf2af47159e12/6b071c5f5506bb38bca5b0ec/FCC_report_and_order_on_SpaceX_Starmind_AI_constellation_11-25-2026.pdf#page=2)
conditionally authorizes backup and emergency radio communications for a
constellation of one million satellites. That tells us the proposed fleet
size. It leaves the procurement schedule and the number of designs open.

[SpaceX’s May 2026 filing](https://www.sec.gov/Archives/edgar/data/1181412/000162828026036936/spaceexplorationtechnologi.htm)
gives a separate long-term goal of launching 100 GW of computing capacity
per year. At our assumed 175 kW average per vehicle, that would be about
**571,000 vehicles per year**. The same filing reports about 70 Starlink
satellites per week at Redmond from December 2025 through April 2026,
or 3,640 a year at that pace. A different satellite, factory or power
rating changes the comparison.

A stable million-vehicle fleet with five-year lives would need about
200,000 replacements per year. A single production run could be much
smaller if the design changes every few years. A pump used across
generations might enjoy a much longer run. A [radar](MISSIONS.md) fitted
to 1% of a million vehicles gets only 10,000 orders.

## Where does the discount start?

[The component calculation](REFERENCES.md#power-and-cooling-costs)
puts a 250 kW array at \$500,000 and a 60°C radiator with its coolant loop
at \$778,432. The two-sided panel has a footprint of 185.34 m². This gives
a starting subtotal of **\$1,278,432**.

I hold that price through the first **13,888** vehicles as an experiment.
It matches the number of 72-GPU satellites in the Michigan comparison.
**I chose that starting point.** The authors never assign their prices
to that batch. Giving even the first unit this price favors the factory
if prototypes cost more.

From there to one million identical units is 6.17 doublings.
The [Congressional Budget Office](https://www.cbo.gov/publication/59175)
illustrates a 5% reduction per doubling for satellites. I test that and
stronger possibilities on power and cooling alone. I add **\$300,000**
per satellite for storage, power conditioning, structure, propulsion,
communications, control and integration. This is a round number to test.
I have no supplier quote for that amount.

| Saving per doubling | Final power and cooling | Average power and cooling | Average build | Orbit per useful GPU-hour |
| ---: | ---: | ---: | ---: | ---: |
| 0% | \$1,278,432 | \$1,278,432 | \$1,578,432 | \$3.5295 |
| 5% | \$931,605 | \$1,004,635 | \$1,304,635 | \$3.3864 |
| 10% | \$667,349 | \$783,788 | \$1,083,788 | \$3.2709 |
| 15% | \$469,020 | \$607,231 | \$907,231 | \$3.1786 |
| 20% | \$322,657 | \$467,415 | \$767,415 | \$3.1055 |

The starting quantity matters even with the same order. With 10%
savings and a million units, starting after 1,000 gives an average build
of **\$827,333**. Starting after 100,000 gives **\$1,339,465**. If the
original estimate already assumed million-unit production, applying
another volume discount would count the same saving twice.

## What price would win?

The comparison holds mass at 3,325 kg, the computer at \$4.375 million
in both locations, utilization at 80% and service life at five years.
Both operators earn the [same modeled 10% real return](METHODS.md) at
their break-even prices. The ground facility either shares peak capacity
or reserves the full 250 kW. Both ground computers average 175 kW.

| Ground reservation | Launch | Annual permanent loss in orbit | Maximum average build | Required saving per doubling |
| ---: | ---: | ---: | ---: | ---: |
| 175 kW | \$200/kg | 0% | \$788,372 | 19.17% |
| 250 kW | \$200/kg | 0% | \$1,210,757 | 6.99% |
| 175 kW | \$100/kg | 0% | \$1,120,872 | 9.08% |
| 175 kW | \$200/kg | 3% | \$473,767 | 38.26% |

<!-- interactive -->

One way to challenge my \$300,000 estimate is to take it out. At 10%
savings, the first row leaves just **\$4,584** after average power and
cooling for every other spacecraft system. The second leaves **\$426,968**.
The same factory could beat a customer’s dedicated ground facility and
lose to a competitor sharing power capacity.

The 10% case also wins the third row. Its maximum delivered launch price
against shared capacity is **\$111/kg**. If a quarter of power and cooling
costs cannot fall, the required savings on the rest rise from 19.17% to
**33.52%** in the first row. A production line can improve assembly time
without getting the same discount on raw materials.

## Could it make money?

At a steady \$3.50 per useful hour with 10% manufacturing savings per
doubling and \$200/kg launch, an average satellite has **+\$438,000** in
net present value at 80% utilization. The operator must sell about **74.8%**
of all hours to break even. Sell 70% instead and the result is **−\$399,000**.
Keep 80% but let prices fall 10% a year and the result is **−\$664,000**.
These cases assume no permanent losses.

Where would the customers come from? A million active machines of this
size would draw **175 GW** for computing and need buyers for **504.6 billion
GPU-hours a year** at 80% utilization. Cumulative production can reach a
million even if far fewer are active at once. Only the active machines
need customers today.

I would ask a supplier for prices by batch and a buyer for a commitment
to buy useful output at a stated price. **Manufacturing scale could change
the verdict**, especially at lower launch prices. The proposed fleet size
alone gives us neither contract and no defensible break-even year.

## Reproduce the calculation

Run the [production model](manufacturing.py) with Python 3.8 or newer.
It uses the [component check](check_papers.py) and the [cost model](economics.py).
For example, try a shorter run, a later starting point, a fixed component
share or a separate billion-dollar development program.

```sh
python3 manufacturing.py
python3 manufacturing.py --units 100000 --reduction 0.05
python3 manufacturing.py --start 100000
python3 manufacturing.py --fixed-share 0.25
python3 manufacturing.py --development 1000000000
python3 manufacturing.py --other 0
```

<details>
<summary>Equations and limits of the comparison</summary>

Use a [unit learning curve, pp. 19–20](https://s3vi.ndc.nasa.gov/ssri-kb/static/resources/18.%20Cost_Module_V1.0.pdf#page=19).
Let **B** be the initial power and cooling subtotal, **n** the total number
produced, **n₀** the size of the initial batch and **d** the fractional
saving per doubling. For the first batch both unit and average cost equal B.
After it, the average is the area under the unit cost curve divided by output.

```text
x = n / n₀
b = log₂(1 − d)
end cost = B × xᵇ
mean cost = B × [1 + (x^(1+b) − 1) / (1+b)] / x
```

For b = −1, use ln(x) for the fraction inside the brackets.
This continuous approximation is within a dollar per satellite of summing
individual units in the million-unit examples. If a share f stays fixed,
apply the curve to (1 − f) × B and add f × B back to each result. Add the
remaining spacecraft cost and any development expense divided by n to the
mean. The script searches for the smallest d that meets each build limit.

The \$1.05 million allowance from Part 1 is replaced in full. Computer,
launch and operations are charged separately. Cheaper commercial processors
could also benefit ground operators. Development is zero in the table.
Adding \$1 billion would add \$1,000 per unit at a million units or \$100,000
at 10,000. Higher volume cannot by itself restore speed lost to a
[custom computer design](HARDWARE.md).

All build costs use constant dollars. The hourly results compare identical
missions valued at each launch date. A company-wide valuation would need a
production calendar, factory capital, financing, launch failures, disposal,
customer growth and evolving terrestrial prices. See the
[manufacturing references](REFERENCES.md#manufacturing-sources) and
[open questions](PLANS.md).

</details>

**Next** · [What should an orbital computer observe?](MISSIONS.md)
