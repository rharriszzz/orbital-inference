# What the research says about orbital AI

**Reading guide for the [Orbital Inference series](https://rharriszzz.github.io/orbital-inference/) · 22 December 2026**

[Download the seven-page guide](reading-guide.pdf) · [BibTeX](references.bib) · [RIS for reference managers](https://rharriszzz.github.io/orbital-inference/references.ris) · [Cite this work](#how-to-cite-this-work)

The strongest practical reason to put a computer in orbit is that the data or the decision is already there. Sending an alert instead of a satellite image can save time and bandwidth. Serving ordinary customers on Earth asks a harder question. Can the spacecraft deliver the same answers at the same speed and quality for less money?

## Four papers to start with

| Question | Read first | What changes |
| --- | --- | --- |
| Would we earn money? | [Lyu et al. · MICRO](https://crucible.eecs.umich.edu/data/papers/paper-30-orbital-ai-datacenter-an-architectural-analysis.pdf#page=7) | Price the solar array and cooling loop separately before accepting the spacecraft budget. |
| What fails? | [Agüera y Arcas et al. · Joule](https://doi.org/10.1016/j.joule.2026.102678) | Google repeated the radiation tests. Part 4 now uses the revised results. |
| What has flown? | [Du et al. · Remote Sensing](https://www.mdpi.com/2072-4292/18/19/3371) | An ISS payload matched ground accuracy after operators reduced the load. |
| Are promises deferring action? | [Howson · Energy Research & Social Science](https://doi.org/10.1016/j.erss.2026.104725) | Investigate whether the promised move changes projects on Earth. |

## What changes in the series

**Costs.** Keep the launch thresholds as conditional results. Using one study’s optimistic prices, the array and cooling system for the 60°C example alone cost **\$1.28 million**. The series allows \$1.05 million for the entire spacecraft excluding the computer and launch. [Check the subtotal](#power-and-cooling-costs) and [vary the production run](SCALE.md).

**Hardware.** Separate accumulated dose, temporary errors and permanent service loss. The memory temperature can limit performance even when a radiator can reject all the heat. See [radiation and memory](#radiation-and-memory) and [hotter computers](#hotter-computers).

**Workloads.** Start with onboard observations. For Earth-based customers, independent batch inference remains the better first test. Small training jobs have flown, and serving a continuing conversation adds a data-transfer problem of its own. See [flight results](#workloads-in-orbit) and [multi-turn chat](#serving-conversations).

**Timing.** No paper I found establishes a year of profitable general service. [Google’s mid-2030s scenario](https://doi.org/10.1016/j.joule.2026.102678) concerns a possible launch price. A forecast of demand, useful life and revenue would be needed as well.

> This targeted review covers 21 freely readable papers and one engineering note. It distinguishes flight results, lab measurements, simulations and arguments. Sources are linked where used. See [Part 5](SCALE.md) for the effect of manufacturing volume.

## How to cite this work

For a result from this series, cite Richard Harris, the article title, *Orbital Inference*, 22 December 2026, and the article URL. [Download the articles as BibTeX](https://rharriszzz.github.io/orbital-inference/articles.bib). For a calculation, include the input values and a permanent link to the Git commit you ran. [GitHub citation metadata](CITATION.cff) describes the code.

For a measurement from a paper, cite that paper directly. The numbers below follow the order of the [BibTeX file](references.bib). [Browse all 26 citation records](https://rharriszzz.github.io/orbital-inference/references.html#bibliography). Entries 1–21 are papers, 22 is a white paper and 23–26 document the manufacturing comparison. Other engineering specifications and videos are linked directly in each article.

## Radiation and memory

**Hardware · [Part 4](HARDWARE.md)**

### 1 · Google repeated the proton experiment

In [Project Suncatcher, Joule (2026)](https://doi.org/10.1016/j.joule.2026.102678), Agüera y Arcas and colleagues report two different vulnerabilities in the Trillium tensor processing unit. The [original report, p. 10](https://services.google.com/fh/files/misc/suncatcher_paper.pdf#page=10) attributed the greatest sensitivity to individual events to high-bandwidth memory (HBM). The [June revision history](https://arxiv.org/abs/2511.19468v2) records a repeat test with improved methods. The published results change the attribution.

**Correction to Part 4 · 22 December 2026**

> Google’s revised proton tests found that high-bandwidth memory was most sensitive to accumulated radiation dose. Processor logic and on-chip SRAM were most sensitive to individual particle strikes. Those strikes could silently change a result. Some uncorrectable memory errors also stopped tests. Neither observation tells us how much useful computing capacity a satellite will permanently lose each year.

The distinction affects which components to protect. In the published tests, silent errors occurred roughly once per 14–20 rad, depending on workload. Uncorrectable HBM errors occurred about once per 44 rad. These are measurements under a proton beam. The calculator’s 0%, 1% and 3% permanent losses remain hypothetical.

### 2 · There is a direct HBM2 temperature experiment

Kwon et al., [Electronics (2023), Figs. 14–15](https://www.mdpi.com/2079-9292/12/1/32), deliberately stretched the refresh cycle to expose retention errors. In one pseudo-channel at a fixed error rate, raising the base logic die from 70°C to 80°C shortened the corresponding cycle from 1.022 s to 0.640 s, about **37%**. That supports the direction of the older DDR3 evidence in Part 4. These are stress-test intervals. Application speed needs a separate measurement.

### 3–4 · Two checks against operating equipment

**On Earth**, [Wu et al., USENIX ATC 2024](https://www.usenix.org/conference/atc24/presentation/wu-ronglong) analyzed over 460 million HBM error events from 19 data centers over more than two years. Correctable and uncorrectable events had different temperature patterns. Error counts alone cannot price lost service.

**In orbit**, [Won et al. (2026)](https://link.springer.com/article/10.1007/s42405-026-01130-w) traced problems to a fragile boot path and possible storage degradation after abrupt power cycling. Limited telemetry constrained diagnosis. A separate controller should preserve logs and manage recovery, including recovery of storage.

## Power and cooling costs

**Economics · [Part 1](README.md) and [the assumptions](METHODS.md)**

### 5 · The most useful independent cost comparison

[Lyu et al. (MICRO 2026)](https://crucible.eecs.umich.edu/data/papers/paper-30-orbital-ai-datacenter-an-architectural-analysis.pdf#page=8) model a million-GPU fleet over 20 years. At the best satellite size in each scenario, the cost per GPU-kW-year in orbit is **1.12, 3.34 and 12.07 times** the corresponding ground cost, from optimistic to pessimistic. The detailed optimistic case assumes \$500/kg launch. The paper also tries \$200/kg in a simpler calculation. None of those ratios directly prices a customer’s answer.

### A new check on our \$1.05 million allowance

I applied the [optimistic column of Table IV](https://crucible.eecs.umich.edu/data/papers/paper-30-orbital-ai-datacenter-an-architectural-analysis.pdf#page=7) to the series’ 250 kW sunlit array and 196 kW heat load. I measure a two-sided panel by its footprint. The array costs \$2/W. A panel costs \$2,000/m² and weighs 2 kg/m². The loop adds 1.1 times that mass at \$1,000/kg. That gives **\$4,200/m² for cooling** before launch. As a check, 151 m² at 4.2 kg/m² gives 634 kg, close to the authors’ 632 kg thermal estimate in Table V.

| Panel | Footprint | Solar array | Panel + loop | Combined | Over budget |
| --- | ---: | ---: | ---: | ---: | ---: |
| 60°C | 185.3 m² | \$500,000 | \$778,432 | \$1,278,432 | \$228,432 |
| 75°C | 150.8 m² | \$500,000 | \$633,350 | \$1,133,350 | \$83,350 |
| 80°C | 141.2 m² | \$500,000 | \$593,175 | \$1,093,175 | \$43,175 |

**Cooling costs more in all three examples.** The bare panels cost less than the solar array. The loop changes the result. Storage, structure, radios, propulsion and integration still need funding. These calculations use assumptions from the study. Supplier prices remain unknown. Different hardware, price per watt or panel conventions could reverse the ordering.

See [Part 5](SCALE.md) for the study’s production assumptions. The [reproduction script](check_papers.py) prints the subtotals and the following two sensitivity tests.

### 6–7 · Mass and replacement must also fit

[Turyshev, Table X, April preprint](https://arxiv.org/pdf/2604.27197#page=25) estimates 34–59 kg per kW of IT load for one 1 MW design. Substituting that range for our 19 kg/kW, changing mass alone, drops the \$121/kg launch ceiling to **\$39–68/kg** with 175 kW reserved on Earth and no permanent losses.

[His August follow-up](https://arxiv.org/abs/2608.27499) models a serviceable architecture in which scheduled upgrades require more operations than random and life-limited replacements. Both papers are 2026 preprints. Our five-year disposable spacecraft has a different replacement bill.

## Hotter computers

**Thermal design · [Part 2](POWER.md) and the [hardware calculator](https://rharriszzz.github.io/orbital-inference/hardware.html)**

### Would the hardware recommendation change?

Keep Part 4’s original total cost and compare its \$100,000 custom offer at 95% speed with the selectively protected computer. Raising the effective radiator from 60°C to 80°C saves 44.11 m². The two computers tie if each square metre removed cuts the delivered spacecraft cost by **\$4,388**.

| Assumed saving per m² removed | Custom cost per useful hour | Cheaper orbital design |
| --- | ---: | --- |
| \$2,000 · original assumption | \$3.4310 | Selective protection |
| \$4,200 · panel and proportional loop | \$3.3776 | Selective protection |
| \$5,040 · also avoid 4.2 kg at \$200/kg | \$3.3572 | Custom |

The protected design costs \$3.3730 per hour. The last row requires nearly everything to shrink with panel area. Even there the custom design costs more than both reference ground cases. If pumps stay the same or the launch slot is fixed, the actual saving falls. This is a separate sensitivity test. It leaves the starting mission budget intact and does not add the power and cooling subtotal a second time.

### 8 · A different way to reduce mass

[Gaalema, Indyk and Staley, April 2026 preprint](https://arxiv.org/abs/2604.07760) put solar cells, processors and heat spreaders together on thousands of small panels. Their proposed 16 MW, 150 tonne satellite implies about 9.4 kg/kW. Sharing structures could help keep chips cool. The estimate depends on custom parts, deployment of a 2.2 km structure and continuous sunlight. It is a concept with no demonstrated production price.

### 9 · A chip conceived for a limited radiator

[Mugdho, Hasan and Wang, Space-CIM, ISLPED 2026](https://arxiv.org/html/2606.05741v1) simulate computing within memory to reduce data movement and hot spots. Their largest gains occur when a GPU would throttle severely. A purchasing test still needs comparable model quality, answers per second, yield and fully burdened cost.

### 22 · How to count both faces

[Redwire, Fig. 8](https://rdw.com/wp-content/uploads/2026/05/RDW26-053-ODC-Power-Thermal-Study-White-Paper-R11-Digital.pdf#page=10) explicitly counts both faces. A 3.25 m square offers 21.125 m² of emitting surface. Its modeled interface peaks at 48°C at 8 kW and 66°C at 10 kW. Interface, average panel and memory temperatures are three different measurements.

## Workloads in orbit

**Workloads · [Part 3](WORKLOADS.md) and [observation missions](MISSIONS.md)**

### 10 · Inference has flown, with a thermal limit

[Du et al., Remote Sensing (2026), §3.5](https://www.mdpi.com/2072-4292/18/19/3371) ran a compact Earth-observation model on the IMAGIN-e payload aboard the International Space Station. They used previously loaded satellite images. Sustained inference triggered thermal shutdowns. Limiting the job to eight CPU cores at 2 GHz allowed all three tasks to finish.

Accuracy matched the corresponding ground tests to the reported precision. The team did not have onboard timing to publish. That gap is important. Identical accuracy still leaves the number of acceptable results per hour unknown.

### 11 · A small training job has also flown

[Lupu et al., Learning in Orbit, October 2026 preprint](https://arxiv.org/html/2610.19122v1) describe a 6U CubeSat with a Jetson processor. The team selected 40 images of the Moon, supplied labels from Earth and started with existing weights. A two-stage training run took about 13 minutes. The spacecraft then used the model to point itself.

This is a real reason to train in space. The target changes and the machine that must react is already there. The result says little about the cost of synchronizing hundreds of computers for a language model.

### 12 · When satellites collect the data

[Chabra et al., OrbitalBrain, NINeS 2026](https://doi.org/10.4230/OASIcs.NINeS.2026.5) emulate distributed learning using traces from Planet and Spire. In their image tasks, they report **1.52 to 12.4 times** the speed of comparison methods in reaching target accuracy. Sending every image down to Earth can take longer than processing some data onboard. The paper evaluates image training, a much smaller problem than training a frontier language model.

### 13 · When the computers must wait for each other

[Van Berkel, July 2026 preprint, §§IV–V](https://arxiv.org/pdf/2607.14172#page=5) examines how much traffic can cross from one half of a satellite network to the other. The arrangement of links and the training algorithm both matter. A fast laser between two nodes can coexist with a slow cluster.

**Keep the 9.55 Tb/s illustration in Part 3 tied to its specific 200-replica ring.** A different distribution of the model changes what crosses the links. Compare time and cost to reach equal model quality.

## Serving conversations

**Earth-based customers · [Part 3](WORKLOADS.md) · Four recent preprints**

A single short request can be cheap to transmit. In a conversation, the processor may also need the stored results of earlier turns. The satellite holding those results moves. Returning to it, copying the state, or recreating it on another computer each has a cost.

### 14 · Assigning one conversation to one computer group

[Guo et al., AsterMind V1, November 2026, Table 9](https://arxiv.org/pdf/2611.35599#page=21) replayed 24 hours of requests in simulation. Their first-token times tell two different stories depending on where you look in the distribution.

| Assignment rule | Median first token | 99th percentile | Median full answer |
| --- | ---: | ---: | ---: |
| Nearest available group | 119.5 ms | 639.1 ms | 5.44 s |
| Keep the conversation together | 121.0 ms | 359.3 ms | 4.75 s |
| Least loaded group | 162.8 ms | 387.4 ms | 3.79 s |

Keeping a session together barely changes the median first token compared with the nearest group, yet cuts the 99th percentile by about 44%. Choosing the least loaded group gives the quickest median completion. All three rules were tested in simulation. The study offers no measured price advantage over a terrestrial service.

### 15 · Moving or reconstructing previous work

[Lin et al., AstraLLM, November 2026](https://arxiv.org/abs/2611.40049) combine orbital paths and production request traces in a network simulator. They choose where each turn should run and what to do with the stored attention data. This is a way to test the costs hidden by a simple count of prompt and answer bytes.

### 16 · Splitting one request across satellites

[Troch et al., November 2026](https://arxiv.org/abs/2611.20893) distinguish a large transfer once per request from small messages at every layer and token. With sufficient bandwidth their first case tolerates roughly 1,000 km. Repeated exchanges can make even a few kilometres consequential. Keep tightly coupled operations close.

### 17 · Paying for access to the customer

[Yu et al., December 2026, v2](https://arxiv.org/abs/2612.22339v2) compare two orbital networks. Separate relays cut their weighted deployment index by 37.65% while adding 154 ms to mean latency. Their index combines hardware, mass, power, cooling and launches. It gives no dollar price for service on Earth.

**Best next benchmark.** Replay the same prompts, conversations and batch jobs on Earth and in orbit. Count only correct, on-time answers and charge for relays, retries, interruptions and idle capacity.

## Public claims and emissions

**Public claims · [Part 1](README.md) · A test for the “kick the can down the road” concern**

### 18 · Direct research on the argument

[Peter Howson, Extra terra nullius, Energy Research & Social Science (2026)](https://doi.org/10.1016/j.erss.2026.104725) is the closest paper I found to the question raised by [Angela Collier](https://www.youtube.com/watch?v=fLAlPZsweI4). The perspective draws on fieldwork in the US and Europe and interviews with investors, developers, officials and community groups. Howson argues that financing and political commitments help explain the enthusiasm and examines where environmental burdens may move.

That is grounds to investigate specific claims. I found no controlled evidence that promising orbital capacity reduces public opposition, or that a particular company intends that effect. A working prototype and an exaggerated public promise can coexist.

### 19–21 · The environmental case depends on what gets counted

**The favorable case.** [Aili et al., Nature Electronics (2025), Fig. 6](https://www3.ntu.edu.sg/CorpComms2/Research%20Papers/Nature%20Electronics_Wen%20Yonggang_Space%20Data%20Centres.pdf#page=8) model servers running on orbital solar power. At a four-year server lifetime, their estimated lifecycle emissions per unit of IT energy approach those of a renewable-powered ground facility. They explicitly question whether the chosen servers could last that long in orbit.

**The skeptical case.** [Ohs et al., HotCarbon 2025, corrected preprint](https://arxiv.org/abs/2508.06250) include launch and reentry in comparisons that favor terrestrial computing. [Sarwar, Jiang and Chen (2026)](https://arxiv.org/abs/2608.14557) extend that approach to two AI hardware classes. A heavier, faster computer can have higher total emissions and lower emissions per kWh than a smaller one.

Those studies use different hardware, ground electricity supplies and accounting assumptions. A fair test would compare lifetime emissions per accepted result, including launch, replacement and disposal, against the location actually displaced.

### What would persuade me?

1. Identify the ground facility or expansion the orbital project is expected to replace. Record its grid connection, water demand and planned date.
2. Track delivered orbital work, customer payments and replacements over time. Check whether the ground project actually shrinks, moves or goes ahead unchanged.
3. Until those records exist, assess each ground project on the power and water it will actually use. Count prospective orbital capacity separately.

**Review scope.** I searched arXiv, conference proceedings, journal articles and public author copies through 22 December 2026. I favored measurements, explicit assumptions and competing conclusions. This is a selected reading list. [Reproduce the calculations](check_papers.py).

## Manufacturing sources

**[Part 5](SCALE.md) · Production and price**

* **23 · Model files.** The [archived software for paper 5](https://doi.org/10.5281/zenodo.22698121) separates fleet sizes, component assumptions and cost equations. The Zenodo record lists the creator as Anonymous. The paper identifies this archive in its artifact appendix.
* **24 · Learning.** The [Congressional Budget Office](https://www.cbo.gov/publication/59175) illustrates a 95% learning curve for satellites. Part 5 tests what that rate would do if it applied to the power and cooling components alone.
* **25 · Fleet size.** The [FCC order, pp. 2 and 5](https://eu-assets.contentstack.com/v3/assets/blt23eb5bbc4124baa6/bltf4cdf2af47159e12/6b071c5f5506bb38bca5b0ec/FCC_report_and_order_on_SpaceX_Starmind_AI_constellation_11-25-2026.pdf#page=2) defines the scope and conditions of Starmind’s backup communications authority.
* **26 · Annual capacity.** [SpaceX’s May 2026 registration statement](https://www.sec.gov/Archives/edgar/data/1181412/000162828026036936/spaceexplorationtechnologi.htm) describes a goal of launching 100 gigawatts of computing capacity per year. The number of vehicles depends on their design.
