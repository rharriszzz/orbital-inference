# Would satellites train AI models or answer questions?

[1 · Cost per useful hour](README.md)  /  [2 · Power and cooling](POWER.md)  /  **3 · Training or inference?**  /  [4 · Space hardware](HARDWARE.md)  /  [5 · Manufacturing](SCALE.md)  /  [References](REFERENCES.md)

**My first choice would be independent inference jobs.** Each satellite
holds a trained model and can finish a job by itself. A consumer asking
a question, a business processing documents and a lab generating practice
answers for training could all buy the same kind of computation.

What matters is **how often one computer has to wait for another**.
Consider three jobs for a satellite carrying a copy of a model with
70 billion parameters.

| Job | Data crossing the link | What could hold it up? |
| --- | --- | --- |
| Answer a text request | 8 kB up and 4 kB down in this example | Waiting for a connection, tool call or first token |
| Generate examples for a lab | Requests and answers, plus 140 GB per full model refresh | How often the model changes |
| Train with 199 other replicas | 278.6 GB sent by each satellite per update, with as much received | Waiting for the other workers to finish the exchange |

These are three different links and traffic patterns. All byte counts use
decimal units. The examples below assume the model fits, and set aside
protocol overhead, retries and outages.

## 1. Ask a question

At 100 requests per second, those text payloads require **6.4 Mb/s up and
3.2 Mb/s down**. That's just the data rate. The server still has to produce
the answers, and a user may lose patience while a request waits for a
ground station. A batch of jobs with a deadline hours away gives the
operator much more flexibility than live chat.

[Google reports sending a prompt to Gemma 4 on its orbiting TPU and
receiving a haiku](https://blog.google/innovation-and-ai/models-and-research/google-research/project-suncatcher-satellite-response/).
The next benchmark is how many answers meet a quality and response-time
target during a busy hour. For satellite imagery the customer may value
something else entirely. An early fire alert could be worth paying for
even if processing each pixel costs more than on Earth.

A conversation may require cached results from an earlier turn.
[Four network simulations and analyses](REFERENCES.md#serving-conversations)
show why the small request above can lead to a much larger transfer.
For a [fire or flood alert](MISSIONS.md), the camera or radar already
has the raw data in orbit.

## 2. Generate answers that help train the next model

Suppose a lab sends thousands of math problems to independent workers.
They generate possible solutions. The lab scores the answers and updates
the model on Earth. [NVIDIA documents a training workflow that separates
generation from updating the model](https://docs.nvidia.com/nemotron/latest/nemotron/super3/rl/rlvr.html).
Putting the generation workers in orbit is a hypothetical extension.

The expensive message is the new model. At two bytes per parameter, a full
copy takes **140 GB**. A receiver that actually gets 100 Gb/s needs
**11.2 seconds** to load it over the link. A fleet of 200 needs 28 TB of
deliveries per refresh. Multicast or forwarding can reduce the traffic
sent directly from Earth.

How often can the lab afford to interrupt generation? Start with the
[cost comparison](README.md) most favorable to orbit among the two
reference cases. Reserving 250 kW on Earth costs \$3.337 per useful hour,
against \$3.253 in orbit. Assume the ground alternative can hide its
refreshes, while each orbital refresh stops otherwise billable work.

| Time between refresh starts | Extra orbital time lost | Orbital cost per useful hour |
| --- | ---: | ---: |
| No extra pause | 0% | $3.25 |
| 10 minutes | 1.87% | $3.32 |
| 1 minute | 18.67% | $4.00 |

The satellite can give up **2.52%** of its previously useful time before
its advantage disappears. That is **15.1 seconds in ten minutes**.
At 100 Gb/s, full blocking refreshes must be at least **7 minutes 25 seconds**
apart. Sending only changes or loading a second copy while the first runs
could help. Stale answers that the lab discards hurt in the other direction.

This is a narrow win. At the 175 kW ground allocation Earth is cheaper
before any pauses. The [seasonal power loss](POWER.md) alone could also
use up the entire advantage. Count each lost hour once if outages overlap.

## 3. Update the model together

[Muon Space's Jonny Dyer singles out training bandwidth](https://www.youtube.com/watch?v=18EdMOJdD7w&t=1795s).
Here is a concrete test. Give 200 spacecraft the same dense model and
divide four million training tokens among them for each update. Each
replica works on 20,000 tokens and computes a set of corrections called
gradients. The workers must agree on the combined result.

Arrange the machines in a logical ring. In one pass they sum pieces of
the gradients. In a second pass they distribute the result. Each satellite
sends 199 of the 200 pieces in each pass. Using two bytes per gradient,
that is **2 × 199/200 × 140 GB = 278.6 GB** sent per satellite. It can
receive at the same time.

Assume 36 sustained petaflops per satellite while computing. At about
six operations per parameter per token, each replica needs **0.233 seconds**
of computation. To send 278.6 GB that quickly takes **9.55 Tb/s** of
usable outbound bandwidth per satellite.

![At about 9.55 Tb/s, the transfer takes as long as the computation. The processor works half the time if they run in sequence.](bandwidth.svg)

At **1 Tb/s**, the transfer alone takes 2.23 seconds. Even ideal overlap
leaves the processors computing for at most 10.5% of the step. At
**10 Tb/s**, the transfer takes 0.223 seconds. If the exchange waits
until computation ends, the processors work for only 51% of the step.
The dashed curve shows the optimistic limit if computation can hide
communication completely whenever it lasts long enough.

[Google's Project Suncatcher paper, page 3](https://services.google.com/fh/files/misc/suncatcher_paper.pdf#page=3)
reports a bench demonstration of 800 Gb/s **each way** for a single
transceiver pair and explores combining channels. A 200-machine test
would also have to handle simultaneous traffic, pointing, routing and
the slowest participant. Ground systems have communication costs too.

### Could a different training design win?

Doubling the tokens per update halves the equal-time bandwidth to
4.78 Tb/s. That helps only if the training still reaches the desired
quality efficiently. Splitting one model across spacecraft changes the
messages altogether. Pipeline stages pass intermediate results forward
and gradients back. Splitting individual layers can require exchanges
inside every layer. The ring calculation applies to **replicas**.

[Starcloud's Philip Johnston describes an inference-first plan](https://www.youtube.com/watch?v=94b6i5jI1nE&t=560s).
The strongest test of that choice would compare **cost per accepted answer**
for customers, **cost per usable example** for a lab, and **total cost to
reach the same model quality** for training. A demonstration that finishes
one training run leaves the last question open.

[Small training runs and onboard inference have flown](REFERENCES.md#workloads-in-orbit).
A CubeSat learned to point itself at the Moon. An ISS experiment completed
its inference jobs after operators reduced the load. Both show why a
useful mission can exist at a much smaller scale than the training
cluster above.

<details>
<summary>Equations, references and reproducible calculations</summary>

Use [the calculator](workloads.py) to change the batch size, replica count,
model size, throughput, request sizes, refresh interval or link rates.

```text
refresh seconds = model GB × 8 / receiver Gb/s
extra lost fraction = blocking refresh seconds / interval seconds
adjusted cost = baseline orbital cost / (1 − extra lost fraction)
maximum extra lost fraction = 1 − baseline orbital cost / ground cost

compute seconds = 6 × parameters × global tokens / (replicas × FLOP/s per replica)
transfer seconds = GB sent × 8 / (1,000 × outbound Tb/s)
serial step = compute seconds + transfer seconds
ideal overlap step = max(compute seconds, transfer seconds)
```

The model omits per-message latency, optimizer time, memory limits, local
communication, checkpoints and failures. The 36 petaflops and link rates are
inputs for comparison. The six-operation estimate omits context-dependent
work. Faster processors need proportionally faster links at fixed batch size.

- [Kaplan et al., section 2.1](https://arxiv.org/pdf/2001.08361#page=7) gives the dense training approximation.
- [NVIDIA's collective communication notes](https://github.com/NVIDIA/nccl-tests/blob/master/doc/PERFORMANCE.md) derive the data volume.
- [NVIDIA's parallelism guide](https://docs.nvidia.com/megatron-core/developer-guide/latest/user-guide/parallelism-guide.html) distinguishes ways of splitting the work.

```sh
python3 workloads.py
python3 workloads.py --interval 60 --refresh-gbps 100
python3 workloads.py --million-tokens 8 --tbps 1 10
python3 figure.py
python3 -m unittest -v
```

</details>

**Next** · [How much worse can a space computer be and still be competitive?](HARDWARE.md)
