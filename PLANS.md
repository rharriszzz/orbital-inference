# What would change the answer?

[Series](README.md) · [Methods](METHODS.md) · [Research guide](REFERENCES.md) · [Manufacturing](SCALE.md) · [Observation missions](MISSIONS.md)

These are open questions and proposed tests. I would start with two numbers
that a prototype photograph cannot give us. What does a delivered batch of
spacecraft cost, and how many acceptable answers can a customer buy over
its working life?

## Ask for the cost of a batch

Obtain comparable prices for a 250 kW array, a 185 m² two-sided radiator
and its coolant loop. Ask for the first lot, the next lot and the
cumulative average at 1,000, 10,000 and 100,000 deliveries. Record the
date, order size, annual rate, yield, qualification, warranty and which
engineering and tooling costs are included. Quote the battery, radios,
propulsion, structure and integration separately.

[Part 5](SCALE.md) gives a useful target. At \$200/kg, with shared ground
capacity, no permanent losses and \$300,000 of other spacecraft costs,
average power and cooling must fit inside **\$488,372**. A quote at a
different mass changes the launch bill. Check those two numbers together.

Keep a production history by component. A common pump may carry over to
a new model even if the processor and antenna change. Compare the savings
from reuse with the cost of keeping an older design in production. Model
what happens to capital recovery if the order stops early.

## Measure useful work in flight

| Test | What to record | What it would settle |
| --- | --- | --- |
| Replay a fixed queue on Earth and in orbit | Model version, quality, deadlines, retries, outages and energy per accepted answer | Whether a useful GPU-hour buys equal work in [Part 1](README.md) |
| Run a multi-turn conversation through a handoff | Cache transfers, route changes, first-token delays and time to finish | Which [network assumptions](WORKLOADS.md) survive a moving constellation |
| Increase the coolant temperature under load | Panel, coolant, processor and memory temperatures, refresh traffic, pump power and throughput | How much heat can use the hotter [radiator](HARDWARE.md) |
| Follow a flight cohort over time | Corrected errors, silent errors, restarts, recovery time, permanent losses and early retirements | Whether failures reduce billable hours temporarily or permanently |

A corrected memory error counts as lost work only if it actually costs time
or spoils a result. Keep a separate measure of undetected errors discovered
by later checks. [The radiation experiments](REFERENCES.md#radiation-and-memory)
help choose which signals to log.

## Price the instrument mission separately

Start with [fire detection and flood mapping](MISSIONS.md). Compare a
small computer on each sensor, a shared processor in orbit and processing
on Earth. For each option record the first opportunity to observe, time
to a verified alert, missed events, false alarms and cost per useful alert.
A fast algorithm cannot remove the wait for the next overpass.

Test actual passes over one region across seasons. Include clouds, field of
view, downlink opportunities, pointing, battery reserves and the temperature
limits of the detector. Measure lost computing sales when the instruments
take priority. Ask what a customer would pay for the time saved.

## Put the factory and the customers on one calendar

Build a year-by-year schedule of production, launches, replacements and
retirements. Distinguish satellites built, satellites launched and satellites
earning revenue. Charge for factory capacity before delivery, launch delays,
insurance, ground links, failed deployments, disposal and financing.
Compare whole-vehicle replacement with replacing the computer alone.

On the demand side, separate signed purchases from capacity announcements.
Track realized prices and sold hours by workload. Give the terrestrial
competitor the same opportunity to buy cheaper chips and improve efficiency.
Revisit a calendar date for profitability only when both supply and demand
can be tied to that schedule.

## Test claims about projects on Earth

For each claim of environmental relief, identify the ground project that
would otherwise be built. Keep dated copies of the original proposal,
utility agreements, permits and subsequent changes. Compare promised and
delivered computing capacity, grid load and water demand. Include launch,
replacement and reentry in a [lifetime comparison](REFERENCES.md#public-claims-and-emissions).

Look for evidence in public hearings and decisions that the orbital promise
affected a permit, concession or delay. A ground expansion that goes ahead
unchanged weakens a displacement claim. Establishing an effect on public
opinion or a speaker’s intent takes additional evidence.

## Keep a record of revisions

For each new result, save the paper version, table or figure, units, affected
assumption and the Git revision used for comparison. Retain conflicting
results and explain which comparison changed. The [Part 4 correction](HARDWARE.md#could-bigger-memory-cells-change-the-answer)
is an example. The next useful addition would be an archived set of dated
supplier and flight measurements with permission to publish them.
