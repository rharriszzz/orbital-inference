# How much worse can a space computer be and still be competitive?

[1 · Cost per useful hour](README.md)  /  [2 · Power and cooling](POWER.md)  /  [3 · Training or inference?](WORKLOADS.md)  /  **4 · Space hardware**  /  [5 · Manufacturing](SCALE.md)  /  [References](REFERENCES.md)

Suppose a computer built for space costs an extra \$100,000. It can run
hotter, so the spacecraft needs a smaller radiator. It also keeps working
for five years without losing any capacity. There's just one drawback.
It answers 95 questions in the time a standard machine answers 100.

**Would you buy it?** In this example it narrowly beats the standard
computer in orbit. I'd still buy a third design that keeps the commercial
processor and protects selected components. But give the custom machine
three more answers in the same time, and **it becomes the cheapest of the
three to fly**.

That small difference is worth measuring before anyone commits to a new
chip. [Try the numbers yourself](#try-your-own-assumptions).
All three designs below are experiments on paper. They run the
same model at 175 kW and get credit only for answers meeting the same
quality and response-time targets.

## Two computers that went to Mars together

NASA sent two very different answers to the hardware question on the same
mission. [Perseverance has a spare computer and radiation-tolerant memory](https://science.nasa.gov/mission/mars-2020-perseverance/rover-components/).
The [Ingenuity helicopter used a commercial Qualcomm phone processor](https://sma.nasa.gov/news/articles/newsitem/2021/07/21/nepp-investments-and-their-impact-on-ingenuity-s-success).
Its memory sat directly on top of the processor, which complicated the
team's radiation testing.

For a closer comparison, [JPL researchers ran neural networks on commercial
Snapdragon and Myriad X processors aboard the International Space Station](https://ai.jpl.nasa.gov/public/documents/papers/Dunkel-DL-ISS-ASTRA-2022.pdf).
They ran the same classifiers on the ground and checked the answers.
That's a useful experiment to repeat at scale. A machine that quietly
returns bad results can look excellent on a chart of hours online.

I'd protect the computer that controls the spacecraft separately. If one
worker serving text requests fails, another might finish the job. Losing
the ability to point the solar arrays could take the whole service down.
[NVIDIA's Kyber Galaxy design](https://developer.nvidia.com/blog/nvidia-space-computing-platform-expands-computing-in-orbit-and-accelerates-geospatial-agents)
illustrates one approach to selective protection, combining
radiation-tolerant parts with a watchdog that can trigger recovery.

## What reliability buys

Start with the [five-year cost model](METHODS.md). At \$200/kg for launch,
the spacecraft, computer, delivery and discounted operations cost
**\$6.223 million** together. Suppose the standard machine permanently
loses 3% of its remaining capacity at each year end, after repairs by
software and rerouting.

| Year | Standard machine | Custom machine |
| ---: | ---: | ---: |
| 1 | 100.0 | 95.0 |
| 2 | 97.0 | 95.0 |
| 3 | 94.1 | 95.0 |
| 4 | 91.3 | 95.0 |
| 5 | 88.5 | 95.0 |

The numbers are useful answers per unit of time. The custom machine
overtakes the standard one in year three. The early years count more
at a 10% discount rate. Across all five years, the standard machine
delivers 94.72% of the discounted output of a perfect machine. The custom
one delivers 95%. **That lead is worth just \$18,242 per spacecraft.**

If both machines kept all their capacity, the 5% slowdown alone would
require **\$311,134 in savings** elsewhere to break even. That's 5% of
the entire mission cost. The rocket and the solar array still have to be
paid for when the computer runs slowly.

## How much does running hotter save?

The [thermal calculation](POWER.md) calls for about 196 kW of heat rejection
while the battery recharges. With two active faces, a 60°C radiator needs
185.3 m² of panel. At 80°C it needs 141.2 m². That's **44.1 m² saved**.
For cooling alone to offset the 5% slowdown at equal reliability and
equal computer price, each square metre removed would have to save
about **\$7,054**.

Put a hypothetical \$2,000 on each square metre we can eliminate, including
the launch cost of its mass. Keeping the same pumps or paying for the same
launch slot could make the actual saving smaller. Here the radiator saves
**\$88,217**. Add that to the reliability advantage after the slowdown,
and the most we can afford to pay extra is **\$106,460** using unrounded
values. A \$100,000 quote leaves only \$6,460 of room. At that price
and speed, the custom computer can afford to lose just **0.057%** of
its remaining output each year before the standard machine wins.

![Maximum hardware premium by throughput and permanent loss. At 95% throughput with zero annual loss, a 60°C radiator permits an $18,242 premium and an 80°C radiator permits $106,460.](hardware.svg)

Pick a panel temperature, then follow the line for the custom machine's
annual loss. The marks show the 95% example. With **1% annual loss** on
the custom machine, the right-hand ceiling falls to **−\$5,440**. Even
after saving radiator area, the operator needs a discount on the computer.

## Could bigger memory cells change the answer?

A hotter chip only helps if the heat can leave through a hotter panel.
In a pumped loop without a heat pump, the chip has to run hotter than the
coolant, and the coolant hotter than the radiator where it transfers heat.
[NASA demonstrated a silicon carbide oscillator at 460°C](https://science.nasa.gov/science-research/science-enabling-technology/technology-highlights/electronics-demonstrate-operability-in-simulated-venus-conditions/).
That particular circuit had 12 transistors. A competitive AI computer
also has to keep dense memory and its interconnects working at speed.

Dynamic memory stores a bit as charge on a small capacitor. At fixed
voltage, more capacitance stores more charge. At fixed leakage, that gives
the reader more time before the signal fades. [MIT's explanation of DRAM
geometry](https://ocw.mit.edu/courses/6-004-computation-structures-spring-2017/pages/c14/c14s1/)
shows how a deeper capacitor can add plate area without widening the cell.
If the cell *footprint* instead grows by 25%, the same array area holds
20% fewer bits, assuming the rest of the layout stays fixed.

Two different effects matter here.

* **Heat.** [Liu and colleagues, section 4.1](https://people.inf.ethz.ch/omutlu/pub/dram-retention-time-characterization_isca13.pdf#page=6)
  found that a 10°C rise shortened typical retention time by about 39% in
  their DDR3 study. More frequent refresh can consume power and bandwidth.
  [Kwon et al., figures 14–15](https://www.mdpi.com/2079-9292/12/1/32)
  tested stacked HBM2 directly. Raising the base logic die from 70°C
  to 80°C shortened the refresh interval at one error threshold by 37%
  in one pseudo-channel. The researchers deliberately stretched the
  intervals to expose failures. The application speed penalty is unknown.
* **Radiation.** In [Google’s revised proton tests](https://doi.org/10.1016/j.joule.2026.102678),
  high-bandwidth memory was most sensitive to accumulated radiation dose.
  Processor logic and on-chip SRAM were most sensitive to individual
  particle strikes. Some strikes silently changed results. Some
  uncorrectable memory errors halted tests. Neither result gives an
  annual rate of permanent capacity loss.

**Correction · 22 December 2026.** An earlier version followed the
[original report, page 10](https://services.google.com/fh/files/misc/suncatcher_paper.pdf#page=10)
in attributing the greatest single-event sensitivity to high-bandwidth
memory. The authors [repeated the tests](https://arxiv.org/abs/2511.19468v2).
[Compare the lab and field evidence](REFERENCES.md#radiation-and-memory).
The calculator uses hypothetical loss rates throughout.

Suppose memory and other components still need a separate 60°C loop for
**a quarter of the heat**. The remaining three quarters can use the 80°C
panel. Even giving the second loop free plumbing, we now need 152.3 m².
The premium ceiling drops to **\$84,405**. That changes the purchase
decision. Measuring the fraction of heat that can really leave at 80°C
matters more here than the maximum temperature printed on a processor.

## Which design would I fly?

These are deliberately hypothetical offers. Each premium includes the
per-spacecraft share of design, manufacturing, qualification and integration
costs, before any radiator savings.

| Computer in orbit | Initial useful throughput | Annual loss | Panel | Extra price | Cost per useful GPU-hour |
| --- | ---: | ---: | ---: | ---: | ---: |
| Standard | 100% | 3% | 60°C | $0 | $3.435 |
| Selective protection | 99% | 1% | 60°C | $50,000 | **$3.373** |
| Custom | 95% | 0% | 80°C | $100,000 | $3.431 |
| Same custom offer, faster | 98% | 0% | 80°C | $100,000 | **$3.326** |

At the quoted price, with no permanent losses and all the heat on the
hotter panel, the custom machine needs the following initial performance.

| To match this alternative | Required throughput relative to standard |
| --- | ---: |
| Standard computer in orbit | 94.90% |
| Selectively protected computer in orbit | 96.63% |
| Earth, with 250 kW of construction reserved for this computer | 97.67% |
| Earth, with 175 kW charged to this computer | 104.59% |

**If I can buy at the cheaper ground site, I'd keep the work on Earth.**
Even the faster custom offer loses there. If the job has to fly, selective
protection wins at 95% custom throughput. The custom design wins at 98%.
Those thresholds give a hardware team a specific performance target.

I would ask for one experiment before choosing. Run identical requests on
all three designs, repeat at several coolant temperatures and check the
answers against a reference. Record useful answers per second, refresh
traffic, restarts, power at the plug and heat delivered to each loop.
Then track how much capacity actually stays lost after recovery. A beam
test can identify a vulnerable part. A fleet's operating history is what
would let us put a credible price on protecting it.

The choice can also turn on how much of the cooling loop shrinks with
the panel. [A separate calculation](REFERENCES.md#hotter-computers)
puts the tipping point at \$4,388 saved per square metre for the original
custom offer versus selective protection.

## Try your own assumptions

Open the [live calculator](https://rharriszzz.github.io/orbital-inference/hardware.html).
You can save a copy for offline use from that page. Or use the
[Python calculator](hardware.py) with no extra packages.

```sh
python3 hardware.py
python3 hardware.py --speed 0.98
python3 hardware.py --loss 0.01
python3 hardware.py --cool-share 0.25
python3 hardware.py --standard-loss 0 --per-m2 0
python3 hardware.py --help
```

<details>
<summary>Reproduce the break-even lines and inspect the assumptions</summary>

Use part 1's total cost as the budget for a reference spacecraft already
equipped with a 60°C radiator and enough generation to meet part 2's
250 kW sunlit requirement. This is a new reference design at the same
assumed price. The earlier 160 m² example would be too small at 60°C.
Resize the panels for 195.96 kW with no reserve margin. Keep the power
budget fixed and count only costs that disappear with removed area.

Let the candidate's initial useful throughput relative to the healthy
standard machine be **s**, its annual loss fraction **l**, and its quoted
premium **P**. The [discount factor F](METHODS.md) uses year-end output.
Each useful GPU-hour represents the same number of acceptable answers.

```text
H = 504,576 × s × F(5, 1 − l)            discounted equivalent GPU-hours
A = heat in watts / net watts per m²    panel footprint at each temperature
S = (A60 − Anew) × (1 − cool share) × avoided dollars per m²
C = 6,090,000 + 35,000 × F(5, 1)        baseline discounted cost

cost per useful hour = (C + P − S) / H
maximum premium against an alternative costing g per hour = g × H − C + S
```

Solve that last equality for **s** with price and loss fixed to get the
throughput thresholds. Hold speed and price fixed and increase **l** until
costs tie to get the annual loss limit. All three thresholds change one
input at a time. The 3%, 1% and 0% rates are stress tests. Actual speed,
power, retention, production volume and reliability may change together.
Charge extra shielding, plumbing and their launch mass to the premium.
Avoid counting recoverable errors again as permanent losses.

</details>

**Next** · [What if we build a million satellites?](SCALE.md)
