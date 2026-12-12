# Water Leak Detection Methods — Engineering Information Sheet

> **Status: survey / reference document. Nothing in it is a result of this project.**
>
> Added to the repository 2026-08-12 as background for the A1 problem statement and for the video introduction. It contains **no** *Calculated*, *Simulated*, *Inspected* or *Measured* value belonging to A1 — where a number from this project is quoted, §10 names the document it comes from.
>
> **Sourcing:** §9 names the manufacturers whose public documentation the principles are consistent with, but the sheet does **not** cite a document and section per claim, and it says so itself — the difficulty ratings are stated as engineering assessments, not manufacturer specifications. Read it as an orientation map, not as a citable source. Anything from it that ends up load-bearing in A1 has to be re-sourced to a named datasheet page, per the project's engineering rules.
>
> **One direct tension with A1, stated here rather than left to be discovered:** §3.1 and §6 both recommend AC or polarity-reversing excitation and advise against continuous DC on exposed electrodes. **A1 uses continuous DC.** That is a deliberate v1 decision with an accepted, documented limitation — see §10.3.

## 1. Purpose and scope

This document summarizes the main physical detection principles used in practical water-leak sensors and water-leak monitoring systems. It covers both:

1. **Direct leak detection** — the sensor detects water that has reached a probe, cable, tray, sump, or sensing surface.
2. **Indirect leak detection** — the system infers a leak from changes in flow, pressure, sound, temperature, or other process variables inside or around a pipe.

The list is intended to be broad enough for product concept selection. Very specialized laboratory-only methods are not included.

### Difficulty scale

| Rating | Engineering difficulty | Typical meaning |
|---|---|---|
| **1 / 5** | Very low | Simple analog/digital threshold, little calibration |
| **2 / 5** | Low | Straightforward electronics, some mechanical/environmental design |
| **3 / 5** | Medium | Calibration, compensation, signal processing, or careful mechanics required |
| **4 / 5** | High | Complex algorithms, installation-dependent behavior, or specialized transducers |
| **5 / 5** | Very high | Distributed infrastructure, advanced analytics, or expensive specialized hardware |

> **Important:** Difficulty refers mainly to designing a reliable product, not merely connecting a purchased sensor module.

---

## 2. Quick comparison

| # | Detection principle | Direct / indirect | Typical implementation | Main advantage | Main disadvantage | Difficulty |
|---|---|---|---|---|---|---|
| 1 | **Conductive / resistive point electrodes** | Direct | Two or more exposed electrodes | Lowest cost and very simple | Depends on water conductivity; electrode contamination/corrosion must be managed | **1–2 / 5** |
| 2 | **Conductive sensing cable / tape** | Direct | Two conductive traces running along a cable or ribbon | Detects water over a large area or long distance | Cable can become dirty, contaminated, or difficult to dry/reset | **2 / 5** |
| 3 | **Capacitive sensing** | Direct | Electrode measures dielectric change caused by nearby water | Can work through plastic with no exposed metal | Sensitive to geometry, condensation, hands, dirt, and environmental drift | **2–3 / 5** |
| 4 | **Optical IR / total internal reflection** | Direct | IR LED + photodetector in transparent tip | No electrical conductivity requirement; fast solid-state detection | Optical surface contamination and mechanical placement matter | **2–3 / 5** |
| 5 | **Ultrasonic point-level sensing** | Direct | Piezoelectric acoustic coupling changes when liquid covers sensor | No moving parts; independent of electrical conductivity | Higher BOM cost and mechanical/acoustic integration complexity | **3 / 5** |
| 6 | **Mechanical float + reed/Hall switch** | Direct | Buoyant float actuates magnetic/electrical switch | Extremely intuitive and robust for accumulated water | Requires enough water depth and has a moving part | **1–2 / 5** |
| 7 | **Vibronic / tuning-fork sensing** | Direct | Oscillating element changes frequency/damping when wetted | Highly robust industrial point detection | Larger and more expensive than simple leak probes | **3 / 5** |
| 8 | **Thermal / calorimetric sensing** | Direct or indirect | Heated element monitors heat removal by water | Can distinguish media using thermal behavior; no conductivity dependency | Temperature and flow strongly influence result | **3–4 / 5** |
| 9 | **Non-contact optical ToF / radar level sensing** | Direct-by-accumulation | Measures distance to water surface in tray/sump/tank | No contact, no corrosion, can measure level continuously | Needs a defined geometry and measurable accumulated water surface | **3 / 5** |
| 10 | **Humidity / moisture sensing** | Indirect / early warning | RH sensor or moisture-sensitive material | Can detect damp conditions before standing water forms | Cannot always distinguish a leak from normal humidity/condensation | **2–3 / 5** |
| 11 | **Flow / mass-balance leak detection** | Indirect | Flow meter(s), minimum-night-flow, inlet/outlet comparison | Detects leaks without needing water to reach a floor sensor | Small leaks may be hidden by legitimate consumption | **3–4 / 5** |
| 12 | **Pressure / pressure-transient detection** | Indirect | Pressure sensor(s) detect abnormal drops or wave signatures | Useful inside closed pipe networks | Highly dependent on valves, pumps, demand, and network model | **4 / 5** |
| 13 | **Acoustic / vibration leak detection** | Indirect | Microphone, accelerometer, hydrophone, acoustic-emission sensor | Can detect and often localize pressurized pipe leaks | Background noise and pipe material strongly affect performance | **4 / 5** |
| 14 | **Distributed fiber-optic sensing (DAS/DTS)** | Indirect / distributed | Optical fiber measures acoustic or temperature changes along long assets | Very long range and excellent localization | Highest cost and system complexity | **5 / 5** |

---

# 3. Detailed methods

## 3.1 Conductive / resistive point electrodes

### Principle
Two conductive electrodes are placed close to each other. When water bridges the electrodes, its electrical conductivity creates a measurable resistance or current path. The electronics compare the measured impedance/resistance with a threshold.

A better implementation uses a small **AC excitation** or periodically reversed polarity instead of continuous DC. This reduces electrode polarization, electrolysis, and long-term corrosion.

### Advantages
- Very low sensor cost.
- Very small PCB area and low component count.
- Easy to integrate into battery-powered or mains-powered products.
- Fast response once water reaches both electrodes.
- Geometry can be implemented directly on a PCB, with metal pins, spring contacts, stainless-steel contacts, or a separate probe.
- Threshold can be adjusted in firmware or analog circuitry.

### Disadvantages
- Response depends on water conductivity, electrode spacing, surface condition, and contamination.
- Deionized or very pure water has much higher resistance than tap water and therefore requires much higher input impedance/sensitivity.
- Dirt, salts, cleaning agents, condensation, or conductive dust can create false alarms.
- DC excitation can accelerate corrosion and electrochemical migration.
- Exposed contacts may require corrosion-resistant plating/material selection.

### Engineering difficulty
**1–2 / 5 — Very low to low.**

The basic circuit is trivial; the real work is making it reliable over temperature, contamination, aging, EMC, and different water qualities.

### Best use cases
- Compact floor leak sensors.
- Appliance drip trays.
- Under-sink sensors.
- HVAC condensate/leak alarms.
- Low-cost smart-home products.

---

## 3.2 Conductive sensing cable, rope, or tape

### Principle
This is the distributed version of the conductive electrode method. Two or more conductive wires/traces run along a cable, woven rope, or flat sensing tape. Water touching the sensing surface creates an electrical path between conductors.

More advanced systems can also detect cable breaks and estimate the leak position using resistance, impedance, pulse measurement, or addressable cable sections.

### Advantages
- Monitors a large area with one electronic interface.
- Ideal around pipes, racks, server rooms, cooling systems, and perimeter zones.
- Flexible installation around complex mechanical structures.
- Can provide continuous detection along many meters of cable.
- Commercial systems may support cable-break supervision and leak localization.

### Disadvantages
- Contamination can remain in the cable and cause persistent alarms.
- Drying/reset time can be significant after a leak.
- Cable placement has a major effect on detection speed.
- Long cable runs increase EMC, leakage-current, and parasitic-capacitance challenges.
- Cleaning agents or conductive residues can create false positives.
- Localizing the leak adds electronic and algorithmic complexity.

### Engineering difficulty
**2 / 5** for simple detection; **3–4 / 5** if accurate distance-to-leak localization is required.

### Best use cases
- Data centers.
- Liquid-cooled electronics.
- Raised floors.
- Long pipe runs.
- Industrial equipment bases.

---

## 3.3 Capacitive sensing

### Principle
Water has a substantially different dielectric behavior from air. A sensing electrode measures a change in capacitance when water approaches or covers the electrode. The electrode can be exposed, insulated, or located behind a non-conductive enclosure wall.

Possible architectures include self-capacitance, mutual capacitance, frequency-shift oscillators, capacitance-to-digital converters, or capacitive-touch MCUs.

### Advantages
- Can detect water **without direct electrical contact**.
- Electrode can be protected behind plastic, glass, conformal coating, or another dielectric.
- No electrolysis or galvanic corrosion of the sensing electrode.
- Can be integrated directly into a PCB or enclosure.
- Works with low-conductivity liquids because detection is based on dielectric properties rather than a current path through the water.

### Disadvantages
- Sensitive to mechanical geometry and enclosure-wall thickness.
- Water films, condensation, a human hand, nearby grounded metal, dirt, or cable movement can change the measured capacitance.
- Baseline drift with temperature and humidity often requires auto-calibration.
- EMC design can be more difficult than with a simple resistive threshold.
- A large grounded water volume can produce a very different signal than a small isolated droplet.

### Engineering difficulty
**2–3 / 5 — Low to medium.**

### Best use cases
- Sealed products.
- Sensors behind plastic housings.
- Appliances where exposed metal is undesirable.
- Applications requiring detection of low-conductivity water.

---

## 3.4 Optical infrared / total internal reflection sensor

### Principle
An infrared LED sends light into a transparent prism or sensor tip. When the tip is in air, total internal reflection directs much of the light toward a photodetector. When water covers the tip, the optical boundary condition changes and more light escapes into the liquid, changing the photodetector signal.

### Advantages
- Very fast switching response.
- No moving parts.
- Detection does not depend on electrical conductivity.
- Compact solid-state implementation.
- Can be very repeatable when the optical interface is clean.
- Good electrical isolation between sensing physics and the liquid.

### Disadvantages
- Requires direct optical contact between liquid and the sensor tip.
- Deposits, grease, scale, scratches, foam, or persistent droplets may influence the optical path.
- More expensive than simple exposed electrodes.
- Mechanical mounting position is important.
- Usually a point sensor rather than an area sensor.

### Engineering difficulty
**2–3 / 5 — Low to medium.**

### Best use cases
- Leak trays and sumps.
- Pumps and equipment bases.
- Appliances.
- Applications where liquid conductivity varies widely.

---

## 3.5 Ultrasonic point-level sensing

### Principle
A piezoelectric element generates an ultrasonic vibration. The acoustic coupling, attenuation, or resonant behavior changes depending on whether the sensing area is surrounded by air or liquid. The electronics detect this change and switch the output.

This is different from long-range ultrasonic distance measurement; it is commonly used as a solid-state replacement for a float switch.

### Advantages
- No moving parts.
- Can work with many conductive and non-conductive liquids.
- Good for harsh environments when properly packaged.
- Can provide a clear digital point-level output.
- Not dependent on ionic conductivity.

### Disadvantages
- Higher transducer and analog-front-end cost.
- Mechanical mounting and acoustic coupling are critical.
- Bubbles, foam, deposits, or unusual fluid acoustic properties can affect performance.
- More difficult to design from discrete components than resistive or capacitive sensing.

### Engineering difficulty
**3 / 5 — Medium.**

### Best use cases
- Industrial leak sumps.
- Replacement for float switches.
- Applications requiring no mechanical movement.

---

## 3.6 Mechanical float switch with reed or Hall sensor

### Principle
A buoyant float rises when enough water accumulates. The movement actuates a reed switch, microswitch, Hall sensor, or other position sensor.

### Advantages
- Very simple operating principle.
- Easy to validate and troubleshoot.
- Can be electrically passive at the sensing point when using a reed contact.
- Insensitive to electrical conductivity and dielectric constant.
- Low electronic complexity.

### Disadvantages
- Requires a minimum water depth before the float moves.
- Not suitable for detecting a very thin water film.
- Contains a moving mechanical component.
- Debris, scale, ice, sludge, or mechanical obstruction can prevent movement.
- Orientation and installation geometry are critical.

### Engineering difficulty
**1–2 / 5 — Very low to low.**

### Best use cases
- Sumps.
- Condensate pans.
- Drain protection.
- Pumps.
- Applications where several millimeters or centimeters of accumulated water are acceptable before alarm.

---

## 3.7 Vibronic / tuning-fork point detection

### Principle
A fork or resonant mechanical element is driven at its natural frequency. When liquid contacts the element, the oscillation is damped and/or the resonant frequency changes. Electronics detect this change.

### Advantages
- Industrially robust.
- Largely independent of electrical conductivity.
- Good repeatability.
- No free-moving float mechanism.
- Suitable for safety-related industrial point-level and leakage-monitoring applications.
- Less sensitive than capacitive sensing to dielectric variation between different water-based liquids.

### Disadvantages
- Mechanically larger than PCB electrodes.
- Higher cost.
- Requires a piezoelectric drive/detection system and frequency analysis.
- Deposits or heavy contamination can affect the mechanical resonance.
- Usually excessive for a low-cost consumer floor sensor.

### Engineering difficulty
**3 / 5 — Medium.**

### Best use cases
- Industrial sumps and process equipment.
- High-reliability point detection.
- Safety-related liquid monitoring.

---

## 3.8 Thermal / calorimetric water detection

### Principle
A small heater and temperature sensor are used together. Air and water remove heat from the sensor at very different rates. A controller measures the temperature rise, cooling rate, or power required to maintain a defined temperature difference.

Related calorimetric devices are widely used for liquid-flow sensing. The same underlying physics can also be used for wet/dry or medium-presence detection.

### Advantages
- Does not require water to be electrically conductive.
- Can provide additional information about flow or medium condition.
- No optical window is required.
- Can be implemented with solid-state temperature elements.

### Disadvantages
- Ambient temperature strongly influences the raw signal.
- Flowing water removes more heat than stagnant water, so interpretation can be application-specific.
- Consumes more power than passive resistive/capacitive detection.
- Requires thermal modeling, compensation, and stable mechanical construction.
- Deposits can change the thermal path.

### Engineering difficulty
**3–4 / 5 — Medium to high.**

### Best use cases
- Industrial equipment.
- Combined flow/presence monitoring.
- Applications where the sensor already contains a thermal-flow measurement element.

---

## 3.9 Non-contact optical Time-of-Flight or radar level sensing

### Principle
A sensor mounted above a tray, sump, or tank measures the distance to the liquid surface. Optical Time-of-Flight sensors use emitted light and the return signal; radar sensors use RF/mmWave reflections. A leak is detected when an unexpected water level appears or rises.

### Advantages
- No wetted sensor surfaces.
- No corrosion or electrode contamination.
- Continuous level information rather than only wet/dry status.
- Can detect different liquids without relying on conductivity.
- Useful when electronics must remain isolated from the liquid.

### Disadvantages
- The leaked water must accumulate into a measurable surface.
- Requires known mechanical geometry and a clear field of view.
- Reflections from walls, sloped surfaces, foam, transparent liquids, or very shallow films can complicate measurement.
- Higher cost and firmware complexity than simple point sensors.
- Not ideal for an arbitrary floor area where water spreads as a thin film.

### Engineering difficulty
**3 / 5 — Medium.**

### Best use cases
- Drip reservoirs.
- Sumps.
- Condensate tanks.
- Enclosed appliance trays with defined geometry.

---

## 3.10 Humidity or material-moisture sensing

### Principle
Instead of detecting free water directly, the sensor detects increased relative humidity or moisture absorbed into a material. Typical devices are polymer-capacitive humidity sensors, resistive moisture elements, or moisture-sensitive structures integrated into building materials.

### Advantages
- Can detect dampness before visible standing water forms.
- Useful behind walls, insulation, floors, or in enclosed cavities.
- Low-cost RH sensors are widely available.
- Provides environmental information in addition to a binary alarm.

### Disadvantages
- Indirect measurement: high ambient humidity is not necessarily a leak.
- Condensation can produce the same symptom as a plumbing leak.
- Response may be slow depending on airflow and sensor location.
- Requires baseline/trend analysis for reliable alarms.
- A leak may remain undetected if moisture does not reach the local sensing volume.

### Engineering difficulty
**2–3 / 5 — Low to medium.**

### Best use cases
- Building cavities.
- Mold-risk monitoring.
- Under-floor or insulation monitoring.
- Early warning combined with a direct water sensor.

---

# 4. Indirect pipe-leak detection methods

## 4.1 Flow / mass-balance detection

### Principle
A leak is inferred from abnormal water consumption or from a difference between measured inlet and outlet flow. In buildings, algorithms may detect continuous low flow, unusually long flow duration, or unexpected night-time consumption.

### Advantages
- Detects a leak before water necessarily reaches a floor sensor.
- One meter can protect a large downstream installation.
- Can support automatic shut-off valves.
- Useful for hidden pipe leaks.
- Does not require installing sensors at every possible leak point.

### Disadvantages
- Cannot always distinguish leakage from legitimate water consumption.
- Very small leaks can be below meter resolution.
- Intermittent usage complicates the algorithm.
- Localization is poor unless multiple meters/zones are available.
- Requires hydraulic context and often learning/commissioning.

### Engineering difficulty
**3–4 / 5 — Medium to high.**

### Best use cases
- Whole-building leak protection.
- Smart water meters.
- Industrial water networks.
- Automatic main-water shutoff systems.

---

## 4.2 Pressure and pressure-transient detection

### Principle
A leak changes steady-state pressure, pressure decay, or the propagation of pressure waves inside a pipe. Systems analyze pressure values and transient signatures to infer abnormal leakage.

### Advantages
- Can detect leaks inside a closed pipe system.
- Fast transients can provide information useful for localization.
- Pressure sensors are rugged and well established.
- Can complement flow data.

### Disadvantages
- Pumps, valves, faucets, demand changes, and water hammer also create pressure events.
- Requires signal processing and knowledge of the hydraulic system.
- Small leaks may create only weak pressure changes.
- Pipe topology and sensor placement strongly influence performance.

### Engineering difficulty
**4 / 5 — High.**

### Best use cases
- Municipal networks.
- Industrial pipe systems.
- Closed-loop systems with known hydraulics.

---

## 4.3 Acoustic / vibration leak detection

### Principle
Pressurized water escaping through a hole generates structure-borne vibration and acoustic noise. Sensors such as accelerometers, piezoelectric acoustic-emission sensors, contact microphones, hydrophones, or ultrasonic microphones capture this signal. Correlation between multiple sensors can be used to estimate leak position.

### Advantages
- Detects hidden leaks without waiting for visible water.
- Can be retrofitted to existing pipes.
- Multiple sensors can support localization.
- Especially useful for pressurized distribution systems.

### Disadvantages
- Pumps, motors, valves, traffic, machinery, and normal flow create competing noise.
- Plastic pipes attenuate high-frequency leak noise more strongly than many metal pipes.
- Performance depends on pressure, pipe material, diameter, soil, mounting, and leak size.
- Reliable classification requires significant signal processing.

### Engineering difficulty
**4 / 5 — High.**

### Best use cases
- Municipal water networks.
- Underground pipes.
- Industrial pressurized lines.

---

## 4.4 Distributed fiber-optic sensing — DAS / DTS

### Principle
A fiber-optic cable becomes a distributed sensor along hundreds of meters to many kilometers.

- **DAS — Distributed Acoustic Sensing:** analyzes changes in backscattered light caused by strain/vibration and can detect the acoustic signature of a leak.
- **DTS — Distributed Temperature Sensing:** measures temperature continuously along the fiber. Escaping fluid can create a local thermal anomaly.

### Advantages
- Very long monitoring distance from one interrogation unit.
- Continuous spatial coverage rather than isolated point sensors.
- Excellent leak localization potential.
- Fiber is electrically passive along the sensing path and is immune to conventional electromagnetic interference.
- Can simultaneously support intrusion, vibration, temperature, or asset-condition monitoring.

### Disadvantages
- High equipment cost.
- Specialized optical interrogator and signal processing required.
- Installation must provide adequate acoustic or thermal coupling to the asset.
- Complex commissioning and event classification.
- Usually not economically justified for a small appliance or residential room.

### Engineering difficulty
**5 / 5 — Very high.**

### Best use cases
- Long pipelines.
- Tunnels.
- Critical infrastructure.
- District heating/cooling and water transmission systems.

---

# 5. Selection guidance

## Lowest-cost compact leak sensor

**Recommended:** conductive/resistive electrodes.

Use a high-impedance input, AC or polarity-reversing excitation, corrosion-resistant electrode material, hysteresis, debounce, and contamination-aware thresholds.

## Sealed sensor with no exposed metal

**Recommended:** capacitive sensing.

This is especially attractive when the sensor can be placed directly behind a thin plastic wall or enclosure floor.

## Water conductivity is unknown or may be extremely low

**Recommended:** capacitive, optical, ultrasonic, float, or vibronic sensing.

A conductive sensor can still work with high-purity water if the electronics are designed for very high impedance, but the design margin becomes much more application-dependent.

## Large floor area or long pipe route

**Recommended:** conductive sensing cable/tape for localized areas; distributed fiber-optic sensing for kilometer-scale critical infrastructure.

## Hidden pressurized pipe leak

**Recommended:** flow + pressure + acoustic data fusion when practical.

No single indirect signal is perfect; combining multiple independent indicators normally improves confidence and reduces false alarms.

## Safety-relevant industrial point detection

**Recommended:** vibronic, optical, or industrial ultrasonic point-level sensing, depending on required approvals, liquid properties, temperature, pressure, and installation constraints.

---

# 6. Product-design considerations

Regardless of the physical principle, a reliable water-leak detector should consider the following:

- **Water quality:** tap water, rainwater, condensate, distilled/deionized water, glycol mixtures, detergents, salt water.
- **Minimum detectable quantity:** individual droplet, thin film, puddle, or defined liquid depth.
- **Response time:** milliseconds, seconds, or trend-based minutes/hours.
- **False-alarm sources:** condensation, cleaning fluid, metal dust, insects, human touch, humidity, cable contamination, normal water consumption, pump noise.
- **Dry-out and reset behavior:** automatic reset versus latched alarm.
- **Electrode corrosion:** particularly important for conductive probes.
- **Galvanic/electrochemical effects:** avoid continuous DC excitation where exposed electrodes are used.
- **EMC/ESD:** long sensing cables can behave as antennas.
- **Cable supervision:** open-circuit and short-circuit fault detection may be required.
- **Self-test:** valuable for safety-critical applications.
- **Power budget:** especially for battery-operated wireless products.
- **Mechanical placement:** water must physically reach the detector before any local-contact method can react.
- **Ingress protection:** the electronics may need IP-rated isolation even though the sensing element is intentionally exposed to water.
- **Materials:** corrosion resistance, chemical compatibility, mold resistance, and long-term aging.
- **Temperature range:** freezing, condensation, and hot-water leaks can change sensor behavior.
- **Localization requirement:** simple alarm only, zone identification, or exact distance-to-leak.

---

# 7. Practical ranking for common leak-sensor products

| Application | Preferred method | Why |
|---|---|---|
| Battery-powered smart-home floor sensor | Conductive electrodes | Cheapest, lowest power, simplest mechanics |
| Under-sink / washing-machine sensor | Conductive electrodes or cable | Good coverage and simple alarm logic |
| Data-center floor / liquid cooling | Conductive sensing cable | Large distributed coverage and possible localization |
| Completely sealed enclosure | Capacitive | Detects through insulating wall |
| Pure-water system | Capacitive / optical / ultrasonic | Less dependent on ionic conductivity |
| Condensate pan | Conductive probe or float | Very simple and low cost |
| Industrial sump | Float / optical / ultrasonic / vibronic | Robust point-level detection |
| Whole-building pipe leak | Flow + shutoff valve | Detects hidden leaks upstream of visible damage |
| Underground pressurized pipe | Acoustic + pressure/flow analytics | Detects hidden leaks and supports localization |
| Long critical pipeline | Distributed fiber-optic DAS/DTS | Continuous long-range monitoring and localization |

---

# 8. Engineering conclusion

For most compact electronic water-leak sensors, **conductive/resistive detection remains the baseline solution** because it provides the best combination of cost, simplicity, sensitivity, and low power. The main design risks are corrosion, contamination, and variability in water conductivity.

**Capacitive sensing** is the strongest alternative when the enclosure must remain sealed or when exposed electrodes are undesirable. It trades corrosion risk for calibration, drift, and EMC complexity.

**Optical, ultrasonic, float, and vibronic sensors** are strong choices when a defined point or sump level can be monitored and higher component cost is acceptable.

For leaks that occur **inside a pipe and may never reach a local floor sensor**, the problem becomes a system-level monitoring task. Flow, pressure, acoustic, and distributed fiber-optic methods are then more appropriate than simple water-contact detection.

---

# 9. Reference basis

The principles and implementation notes in this information sheet are consistent with public technical documentation from the following manufacturers and engineering sources:

- **OMRON Industrial Automation** — liquid leakage sensors using inter-electrode resistance detection and sensing bands.
- **Texas Instruments** — capacitive liquid-level detection using CapTIvate technology.
- **SST Sensing** — optical liquid-level switches using infrared light and total internal reflection.
- **TE Connectivity** — mechanical float and ultrasonic point-level sensors.
- **Endress+Hauser** — vibronic/tuning-fork and float point-level measurement principles.
- **STMicroelectronics** — non-contact optical Time-of-Flight liquid-level monitoring.
- **ifm electronic** — capacitive and thermal/calorimetric sensing principles.
- **Siemens** — acoustic leak detection and flow-based water-network monitoring.
- **AP Sensing / OptaSense / Yokogawa** — distributed fiber-optic DAS/DTS pipeline leak detection.

**Note:** The difficulty ratings and application recommendations are engineering assessments, not manufacturer specifications.

---

# 10. Where the A1 Water Leak Detector sits on this map

**Added 2026-08-12 for this repository.** Sections 1–9 above are a general survey and were written without reference to A1. This section is the bridge: it says which row of §2 this project builds, why, and what that choice costs — using figures from A1's own documents, each named.

## 10.1 A1 is row 1 of the comparison table

**Conductive / resistive point electrodes, direct detection, difficulty 1–2 / 5** — the cheapest and simplest principle in the survey, and the one §8 calls "the baseline solution" for compact electronic leak sensors. A1's use case is §7's *under-sink / washing-machine sensor* row almost exactly (`docs/00-project-overview/README.md` §Problem Statement).

That is not a coincidence, and it is worth saying plainly on camera: **the project did not pick the method because it was clever. It picked the one an engineer would actually pick, and then went and found out what "difficulty 1–2 / 5" really means.**

## 10.2 §3.1's disadvantages are not theoretical here — every one of them showed up

The survey lists five disadvantages for this method. A1 hit four of them, and they are documented with numbers:

| §3.1 disadvantage | What happened in A1 | Where |
| ----------------- | ------------------- | ----- |
| "Response depends on water conductivity, electrode spacing, surface condition" | The ×10 design margin was **largely consumed by the probe geometry alone**. In A-001's worst-case soft water the built probe reads ≈ 1.2 MΩ and **would not trigger at all** — the largest known limitation of v1 | `decision-journal.md` 2026-08-02, 2026-08-04 |
| "Deionized or very pure water has much higher resistance" | Exactly the A-001 exposure above. The band is **accepted for the water it was measured in, not validated in general** | `requirements.md` D-003, `decision-journal.md` D-012 |
| "Dirt, salts, cleaning agents, **condensation** … can create false alarms" | The calculated condensation-film trigger is **7.9 µm**, possibly 2.8 µm. It is the one bench test still ahead of the schematic freeze (P-8) | `probe-v3-geometry.md` §7, open point 13 |
| "DC excitation can accelerate corrosion and electrochemical migration" | Accepted v1 limitation. Separately, DC polarisation raises a risk the survey does not name — see §10.3 | `system-architecture.md` §System Boundary |
| "Exposed contacts may require corrosion-resistant plating" | The electrode wire is **silver-plated copper** (Conrad 607615). Ag/AgCl is a classically non-polarisable pair, which turned out to matter | open point 24 |

**And §3.1's own summary of the difficulty is the sentence this whole project is a worked example of:** *"The basic circuit is trivial; the real work is making it reliable over temperature, contamination, aging, EMC, and different water qualities."*

## 10.3 The one place A1 knowingly departs from the survey's advice

§3.1 recommends AC or periodically reversed excitation; §6 lists "avoid continuous DC excitation where exposed electrodes are used" as a design consideration. **A1 uses continuous DC**, and the reasons are recorded rather than assumed:

- **What it buys:** the simplest possible circuit, which is the point — the focus topic is resistors, and every part must have a nameable role (LR-003, D-004).
- **What it costs, both parts documented.** Probe electrolysis is an accepted v1 limitation that "must be mentioned honestly in the video" (`requirements.md` §Constraints). And a second effect the survey does not mention: the probe carries ≈ 9 µA of DC for as long as the alarm sounds, so **polarisation could in principle lift the apparent resistance past the 700 kΩ release threshold and the alarm would cancel itself while the water is still there** (open point 9). Headroom is 5.8×; observed drift is ≤ 2.3× against the 8.9× needed. **Not excluded, and not measured.**
- **Where AC would go:** `probe-v2-geometry.md` §9 already anticipated that a large polarisation factor would move AC excitation "from a v2 idea into a v1 requirement". It stayed a v2 idea because the measurement that would have decided it was descoped (D-012).

## 10.4 What the survey is good for in the video, and what it is not

**Good for:** showing that fourteen ways to detect water exist, that they are not interchangeable, and that choosing one is an engineering decision with stated criteria — §5's selection guidance is a decision procedure, which is exactly the brand's "so arbeiten echte Ingenieure" framing.

**Not good for:** any load-bearing number. It cites no document and section per claim (see the status note at the top), and A1's own figures all live in the documents named in §10.2. **Do not quote a difficulty rating as though it were a specification.**
