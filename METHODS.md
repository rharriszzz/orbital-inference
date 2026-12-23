# What goes into the comparison

[Read the article](README.md) · [Inspect the calculator](economics.py) · [Check the tests](test_economics.py)

The comparison asks what an operator must earn for each unit of useful work to
recover all modeled costs, including a 10% real return. All amounts are in
constant US dollars. The model assumes the engineering works and asks how
much room that leaves in the budget.

## Where the numbers come from

| Input | Choice and basis |
| --- | --- |
| Computer | One system with 72 GPUs per spacecraft. [NVIDIA describes 72 GPUs in Kyber Galaxy](https://nvidianews.nvidia.com/news/nvidia-launches-vera-rubin-nvl72-space-computing-platform-in-partnership-with-spacex). The number of systems on board is an assumption. |
| Load | [SpaceX lists up to 250 kW peak and 175 kW average](https://www.spacex.com/spacexai/starmind). Both computers average 175 kW, including time when no customer buys the output. |
| Launch mass | The same specification lists 75 kW per ton. Treating a ton as 1,000 kg, using peak power implies roughly 3,333 kg. The model rounds the mass per average kW to 19 kg, giving 3,325 kg for the whole vehicle. Using average power in the ratio gives 2,333 kg. Try `--mass 2333`. |
| Facility and computer | [JLL's 2026 outlook, page 25](https://www.jll.com/content/dam/jllcom/en/global/documents/reports/research-reports/26-research-global-data-center-outlook-new.pdf#page=25) forecasts \$11.3 million per MW for an air-cooled building and core systems, excluding land and active IT. It gives up to \$25 million per MW for AI technical fit-out. The latter is a rough proxy for installed computing equipment on each side, or \$4.375 million at 0.175 MW. |
| Launch | [Google's launch analysis](https://research.google/blog/exploring-a-space-based-scalable-ai-infrastructure-system-design/) explores prices below \$200/kg if historical improvements continue. Here \$200 and \$100 per delivered kg are hypothetical prices. |

The specifications describe proposed hardware. They do not establish its
production cost, flight mass, reliability or throughput. The rest of the
inputs below are adjustable scenarios.

### In orbit

The spacecraft costs \$1.05 million before computing equipment and delivery.
That allowance covers solar power, storage, cooling, structure, controls,
propulsion, communications and integration. Fixed operations cost \$35,000
per year. The base case gives the spacecraft and computer five years of
service together. Use `--premium` for any extra cost in dollars to fly the
computer.

The operator sells 80% of surviving capacity. A healthy year yields
`72 × 8,760 × 0.80 = 504,576` billed hours. Permanent loss measures the
work the system can no longer do after recovery or rerouting. Losing 3% at
each year end leaves `0.97^4 = 88.53%` available in year five. Costs stay
fixed. Temporary interruptions can be represented by lower utilization.

### On Earth

| Site | Construction per MW | Electricity per kWh | Facility power / IT power | Other operating costs per MW per year |
| --- | ---: | ---: | ---: | ---: |
| Cheap | $8 million | 4.5¢ | 1.10 | $100,000 |
| Reference | $11.3 million | 7¢ | 1.15 | $200,000 |
| Constrained | $15 million | 14¢ | 1.30 | $300,000 |

The building lasts 15 years. The computer lasts five. Operations include
repairs sufficient to maintain output, and 80% of hours are sold. Each asset
has zero residual value at retirement.

The default charges the computer for 175 kW of construction. This assumes the
operator can share capacity or manage peaks. Setting `--ground-capacity-kw 250`
charges it for dedicated peak capacity. Only construction changes. Power and
other operating expenses scale with the average load. At the reference site,
the annual power bill is `175 × 8,760 × 1.15 × 0.07 = $123,406.50`.

## How to reproduce the calculation

Pay for hardware and launch up front. Book revenue and operations at year
end. Let **F(n, q)** be the present value of a payment starting at one dollar
in year one and multiplied by **q** each year for **n** years. With annual
discount rate **r**, the [calculator](economics.py) uses the following sum.

```text
F(n, q) = sum over t = 1 through n of q^(t−1) / (1+r)^t

H = first-year billed hours in orbit
G = annual billed hours on the ground
n = spacecraft life in years
g = ground computer life in years
q = 1 − annual permanent loss fraction

discounted hours = H × F(n, q)
orbital cost = computer + premium + spacecraft build + mass × launch price
               + annual orbital operations × F(n, 1)
orbit per hour = orbital cost / discounted hours

ground per hour = (computer / F(g, 1) + construction / F(15, 1)
                   + annual operations + annual electricity) / G
```

The two hourly costs are constant selling prices that would just repay the
modeled investment. To solve for the **maximum launch price**, multiply
ground cost per hour by discounted orbital hours, subtract all orbital
costs except launch, then divide by kilograms. **Max build** instead holds
launch fixed and solves for the spacecraft budget. A negative maximum means
that even a zero price for that item leaves orbit more expensive.

**Extra in year 1** is the additional price per hour needed in year one
if the customer pays the ground cost per hour in every later year. The
calculator divides any positive present-value shortfall by `H / (1+r)`.

For the separate profit test, let the net price start at **p** and fall by
a fraction **d** each year. Orbital net present value is
`p × H × F(n, q × (1−d)) − orbital cost`. Set this expression to zero to
find the break-even first-year price. At 6% capacity loss and 10% price
decline, the example needs \$4.29 per hour in year one.

```sh
python3 economics.py --loss 0.06 --decline 0.10
python3 economics.py --years 3 --ground-years 3
python3 economics.py --mass 2333
python3 figure.py
python3 -m unittest -v
```

## How to check the assumptions

* [The research guide](REFERENCES.md) distinguishes flight data, bench tests and scenarios. [Download the bibliography](references.bib) or [cite the series](REFERENCES.md#how-to-cite-this-work).
* [Part 5](SCALE.md) replaces the flat build allowance with a manufacturing run. [Check the component prices](check_papers.py) and [compute the run average](manufacturing.py).
* [Observation missions](MISSIONS.md) extend the eclipse calculation to other orbits. [Open questions](PLANS.md) list measurements that could change the comparison.

## What would change the answer?

The best comparison would run the same model on the same requests in both
locations and count answers meeting the same quality and latency targets.
Measure useful output over time, including outages, and compare the full
cost of delivering it. The equivalence of one working GPU-hour across the
two systems is an assumption here.

This calculation does not separately price development, land, insurance,
taxes, launch failures, ground stations, exceptional networking costs or
disposal. It does not simulate eclipse cycles, shared failure modes or
demand. It cannot establish a date for profitable service.
