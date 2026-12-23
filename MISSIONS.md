# What should an orbital computer observe?

[Power and cooling](POWER.md) · [Workloads](WORKLOADS.md) · [Research guide](REFERENCES.md) · [Open questions](PLANS.md)

Orbit and power figures below are estimates for hypothetical spacecraft. The named missions supply reference orbits or engineering evidence.

## First choice for a 575 km dawn–dusk satellite

Give a thermal infrared imager priority over interruptible work. Use a separate low-power processor to find candidate fires. Send coordinates, observation time, confidence and a small image by the quickest available link. Ask a second instrument or spacecraft to check the event at the next opportunity. Keep enough original data to audit false alarms. Compare time from ignition to verified alert, including the wait for the first observation. A 96-minute orbit does not mean a 96-minute revisit.

The [Canadian WildFireSat requirements study](https://www.mdpi.com/1424-8220/20/18/5081) favors observations around the late-afternoon burn peak, near the evening pass of a dawn–dusk orbit. Local time at the equator is only a starting point. Check actual coverage over the customer’s latitude, season, scan width and clouds. [NASA’s EO-1](https://science.nasa.gov/earth/earth-observatory/earth-observing-1-ten-years-of-innovation/) provides a precedent for automatically following up detections from other satellites.

[Rötzer and colleagues](https://arxiv.org/pdf/2605.06273#page=2) describe nine satellites with a fire detector using a Jetson in 10 W mode. The target of under ten minutes begins at overpass. The instrument and the rest of the spacecraft draw additional power. This example gives little reason to dedicate 175 kW to a single detector.

[Flight results and simulations](REFERENCES.md#workloads-in-orbit) show what smaller machines have accomplished. A dedicated instrument may only fly on a small fraction of a [mass-produced fleet](SCALE.md). Price the instrument at the number actually ordered.

## First choice for a computer shared across instruments

Collect radar observations for flood maps, combine them with earlier imagery and relay the changing flood boundary. Use optical observations to check details when the sky clears. [DLR’s EO-ALERT demonstrator](https://elib.dlr.de/188283/1/SO6P1P_DLR_Demonstrating_a_SAR_Satellite_Onboard_Processing-Breit-Helko.pdf) is a laboratory example of forming radar images and extracting information on the same processing chain. [ESA has demonstrated laser relay of Sentinel-1 imagery](https://www.esa.int/Newsroom/Press_Releases/Europe_s_SpaceDataHighway_relays_first_Sentinel-1_images_via_laser).

The alternative is a group of smaller sensor satellites in different orbital planes. They can send selected images to a larger computer for joint analysis. Compare this with sending the same data directly to Earth. Charge for links, pointing, missed connections and additional delay. Put the AI on a separate spacecraft if array motion, pump vibration, heat, electromagnetic interference or obstruction would compromise the instrument.

## What changes with the orbit?

Use 175 kW for computation, 15 kW for the spacecraft, 90% battery round-trip efficiency and tracking arrays. Solar output and usable battery delivery below sustain full load through the worst orbit. The last column caps computing at 175 kW with a 250 kW array, enough storage and the original 160 m², two-sided 75°C radiator.

| Example | Steady extra load | Shadow | Solar needed | Energy delivered in shadow | Available compute |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original, 575 km dawn–dusk | 0 | 21.2 min | 249.6 kW | 67.1 kWh | 175.0 kW |
| Fire, same orbit | 1 kW | 21.2 min | 250.9 kW | 67.4 kWh | 174.3 kW |
| Radar, 693 km dawn–dusk | 3.87 kW | 18.9 min | 245.1 kW | 61.2 kWh | 175.0 kW |
| Optical, 575 km, 10:30 descending | 1 kW | 34.9 min | 312.0 kW | 111.2 kWh | 137.0 kW |
| Optical, 786 km, 10:30 descending | 1 kW | 34.4 min | 301.4 kW | 109.6 kWh | 142.4 kW |
| Weather, geostationary | 1 kW | 72 min | 202.2 kW | 229.2 kWh | 175.0 kW |

<!-- interactive -->

The 1 kW allowance includes an assumed instrument and its supporting electronics. [Sentinel-1](https://sentiwiki.copernicus.eu/web/s1-mission) gives the 693 km orbit and 3.87 kW DC power in a dual-polarization imaging mode. I held that load constant as a stress test. At 30 minutes per orbit it would use 1.94 kWh in that mode, plus whatever is used during other modes. Actual electrical peaks and storage discharge limits need separate checks.

[Sentinel-2](https://sentiwiki.copernicus.eu/web/s2-mission) uses a morning pass for illumination and cloud conditions. The example at 575 km isolates the effect of changing local time alone. With a fixed array, idealized annual computing energy falls to 78.9% of target. If sold hours fall in proportion, the [series assumptions](METHODS.md) of 504,576 billed hours at \$3.50 imply about \$373,000 in annual sales at risk. Work scheduled around observations and fewer idle hours may reduce lost sales. Sensor costs and lost work while processing images are separate.

[GEO](https://oceanwatch.noaa.gov/cwn/platform-types/geostationary-earth-orbit-satellite-geo.html) trades fine spatial resolution for persistence at a fixed longitude. [GOES](https://www.nesdis.noaa.gov/our-satellites/currently-flying/goes-east-west/advanced-baseline-imager-abi) scans selected regions every 30–60 seconds. Its [longest eclipse](https://www.nesdis.noaa.gov/our-satellites/currently-flying/goes-east-west/goes-eclipse-schedule) needs a large battery but leaves most of a day for charging. Recalculate radiation exposure, delivery cost and the optics for this mission. These choices are for mission design before launch.

## Generation and storage

For the 575 km morning example, adding 62 kW of sunlit generation above 250 kW takes approximately 248 m² at the series’ assumed 250 W/m². A source operating continuously would instead need about 38 kW because it supplies electricity in shadow too. More battery capacity alone cannot cover an energy deficit that repeats every orbit. A payload that only draws power in sunlight imposes a smaller storage burden.

For a first design I would add solar area and battery capacity or cut interruptible processing. [NASA’s radioisotope generator](https://science.nasa.gov/planetary-science/programs/radioisotope-power-systems/faq/) starts near 110 W electric. A [40 kW electric fission study](https://ntrs.nasa.gov/citations/20220004670) is comparable in electrical output to that 38 kW gap, but it is a lunar surface concept requiring shielding, power conversion and radiators. At an illustrative 25% conversion efficiency, 38 kW electric leaves 114 kW of extra generator heat before counting the electronics. The existing radiator allowance cannot absorb that load.

## Reproduction

Run [`python3 observation_power.py`](observation_power.py) from the repository root. The script extends the [Part 2 model](POWER.md) using the dot product of the orbit normal and the Sun direction. The two low-orbit crossing times refer to the 18:00 and 22:30 ascending nodes. The second crosses southbound at 10:30. The calculation samples 3,650 solar longitudes with a circular orbit, cylindrical shadow and constant local solar crossing time. It omits reserves, degradation, seasonal changes in solar intensity, time-varying pointing and orbital perturbations. The original 200 W/m² absorbed heat allowance is held fixed. A colder detector may need a dedicated cooling loop regardless of total heat rejection.
