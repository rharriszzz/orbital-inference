# Can cheaper launches make orbital AI competitive?

**1 · Cost per useful hour**  /  [2 · Power and cooling](POWER.md)  /  [3 · Training or inference?](WORKLOADS.md)  /  [4 · Space hardware](HARDWARE.md)  /  [5 · Manufacturing](SCALE.md)  /  [References](REFERENCES.md)

[Read the series online](https://rharriszzz.github.io/orbital-inference/) · [Open the live calculator](https://rharriszzz.github.io/orbital-inference/hardware.html) · [Three videos](#three-videos) · [Build the site](website/README.md)

[Research guide and citations](REFERENCES.md) · [Observation missions](MISSIONS.md) · [Open questions](PLANS.md)

Suppose a satellite can run an AI model for five years. It has enough power,
it can shed the heat, and it can get answers back to customers on time.
What would you pay to launch it?

**In this example, the most you can pay and still match a terrestrial data
center is about \$121 per kilogram. Lose 3% of the remaining computing capacity
each year and that ceiling falls to about \$27 per kilogram.**

The job is *inference*, running a trained model. Think of a queue of short
text requests that one spacecraft can answer on its own. This avoids the
need to synchronize a training run across satellites. A useful GPU-hour
means the work one ground GPU completes in an hour at the same quality and
response time.

## Where the launch savings go

The satellite carries a \$4.375 million computer. The rest of the spacecraft
costs \$1.05 million to build. At 3,325 kg and \$200/kg, the ride costs
another \$665,000. Cut the launch price in half and you save **5.34% of
total discounted costs**, including operations.

Suppose the cheaper flight loses 3% of its remaining computing capacity
permanently at the end of each year. By year five, 88.5% remains. Over the
whole mission you sell **5.28% fewer discounted hours**. That almost exactly
erases the savings. The 3% rate is a stress test. The number to measure in
flight is how much useful work is lost after the system reroutes jobs
around failed components.

![At $200/kg with no losses, an orbital GPU-hour costs $3.253. At $100/kg with 3% annual loss it costs $3.251. Both exceed $3.12 on Earth.](cost.svg)

**Can we build it for \$1.05 million?** That figure is an allowance.
[Applying one paper’s optimistic component prices](REFERENCES.md#power-and-cooling-costs)
to a 60°C radiator and a 250 kW array uses \$1.28 million for those systems
alone. [Part 5](SCALE.md) asks how much the factory would have to save
as production grows.

## Which data center on Earth?

The same satellite can win or lose depending on how much power capacity
the ground operator must build. Both ground cases use 175 kW on average.
The second reserves the full 250 kW peak for this computer.

| Ground capacity charged to the computer | Ground cost per useful hour | Maximum launch price with no loss | With 3% annual loss | With 6% annual loss |
| --- | ---: | ---: | ---: | ---: |
| 175 kW | $3.12 | $121/kg | $27/kg | Even free launch falls short |
| 250 kW | $3.34 | $248/kg | $147/kg | $51/kg |

At \$100/kg and 3% loss, orbit costs about \$3.25 per hour, **between the
two ground estimates**. Can the operator share spare capacity across
computers? That answer can change the verdict.

Matching a competitor's cost and earning a return are separate questions.
At a steady \$3.50 per hour and \$200/kg launch, the satellite's net present
value at a 10% discount rate is **+\$472,000** with no losses and
**−\$215,000** with 6% annual loss. Actual customer prices and flight costs
remain open questions.

What if the computer itself changes? [Part 4 compares three designs](HARDWARE.md)
and asks how much speed a more reliable machine can afford to give up.

## What if the computer is obsolete in three years?

Angela Collier discusses the difficulty of replacing hardware in
[the data centers will not be in space](https://www.youtube.com/watch?v=fLAlPZsweI4).
One way to put a price on that problem is to shorten the useful life of
both computers to three years. Assume the operator retires the whole
satellite but reuses the ground facility. Even with no failures, the cost
at \$200/kg rises to **\$4.92 per hour in orbit** and **\$4.32 on Earth**
in the 175 kW reference case.

There is also a way to test the claim that promising future orbital
capacity postpones action on Earth. [Track a specific ground development](REFERENCES.md#public-claims-and-emissions)
and see whether its power and water commitments actually fall as paying
customers move to space.

## Try a different assumption

Read the [assumptions, sources and equations](METHODS.md) or run the
[calculator](economics.py) with Python 3.8 or newer. It needs no extra packages.
Use the `reference` row to reproduce the comparison above.

```sh
python3 economics.py
python3 economics.py --launch 100 --loss 0.03
python3 economics.py --launch 100 --loss 0.03 --ground-capacity-kw 250
python3 economics.py --loss 0.06 --price 3.50
python3 economics.py --years 3 --ground-years 3
python3 economics.py --help
```

## Three videos

These three videos complement [Angela Collier’s critique](https://www.youtube.com/watch?v=fLAlPZsweI4).
Each offers a claim you can check with the calculators in this series.

1. **Scott Manley · [Is It Really Impossible To Cool A Datacenter In Space?](https://www.youtube.com/watch?v=FlQYU3m1e80) · 24:30.**
   Start with the [radiator calculation at 2:25](https://www.youtube.com/watch?v=FlQYU3m1e80&t=145s).
   At [11:15](https://www.youtube.com/watch?v=FlQYU3m1e80&t=675s) Earth adds heat,
   and at [19:05](https://www.youtube.com/watch?v=FlQYU3m1e80&t=1145s) he asks
   how to move the heat through a large panel. His 20 kW example gives a
   useful starting point for [scaling up to 175 kW](POWER.md).
2. **Philip Johnston, Starcloud · [Why the Cheapest Compute Will Be in Space](https://www.youtube.com/watch?v=94b6i5jI1nE) · 11:51.**
   Hear the developer's case for a [\$500/kg crossover at 2:25](https://www.youtube.com/watch?v=94b6i5jI1nE&t=145s),
   a [radiator estimate at 5:20](https://www.youtube.com/watch?v=94b6i5jI1nE&t=320s)
   and the [intended workload at 9:20](https://www.youtube.com/watch?v=94b6i5jI1nE&t=560s).
   His comparison starts with the cost of a new terrestrial solar project.
   The calculator above starts with grid electricity and counts the work sold.
3. **Madison Malone with Jonny Dyer, Muon Space · [Economics of Space-Based Data Centers Explained](https://www.youtube.com/watch?v=18EdMOJdD7w) · 31:51.**
   At [15:27](https://www.youtube.com/watch?v=18EdMOJdD7w&t=927s) Dyer compares
   annual cost per kilowatt. Skip to [29:55](https://www.youtube.com/watch?v=18EdMOJdD7w&t=1795s)
   for the problem of connecting training machines.
   [How fast would those links have to be?](WORKLOADS.md)

This independent analysis and its code were developed with AI assistance.
