# Power component selection study

25 November 2026. Stage 1 proposals and arithmetic screening. No Ari circuit, simulation or physical validation. These choices do not change the approved user-visible power-button behavior or authorize purchases.

## Working selections

Retain TPS56838RPAR for the main approximately 5.05V rail and TPS26631PWPR for input protection. The working buck inductor is now **Bourns SRP1038A-4R7M**, replacing the original Coilcraft candidate on26 November2026; retain **two Murata GRM32ER71E226KE15L** as the initial output-capacitor bank and **TI CSD19537Q3 + onsemi BSS138LT1G** as the two reverse-protection transistors. Their individual selection/sourcing limits appear in the [power candidate list](../architecture/POWER_COMPONENT_CANDIDATES.csv). This is not a populated-board BOM.

The [TI buck datasheet](../../references/datasheets/tps56837.pdf), **SLVSGM3B, January 2024**, Table 7-2 footnote 1 says to use the next higher listed output rail's inductor/output-capacitor combination for an unlisted rail. At **5.052V**, use the **9V table row: 4.7µH and two 22µF reference capacitors at 500kHz**, rather than copying the 5V row's 3.3µH. A 100pF feedforward capacitor is a starting candidate from that row; its final value, any series damping resistor and loop response remain to verify. The [rendered table](../../reports/sourcing/buck-component-table.png) was visually checked against the original PDF.

The [Bourns original](../../references/datasheets/bourns-srp1038a.pdf), **Rev08/21**, specifies 4.7µH ±20%, **15.5mΩ** maximum DCR at25°C, **17A at20% inductance drop** and **10Arms at40°C reference temperature rise**. Those reference conditions are not guaranteed hot-board limits. The nominal11×10×3.8mm body requires a new footprint and loop/placement review. The [26November ledger](../../reports/costs/live-component-prices-2026-11-26.json) records625 in stock atUSD1.2983 for1+, MOQ/multiple1. TI's higher/closest output-rail L/C direction is retained. Bias/temperature, core loss, fault current, stability and assembly qualification remain open. The earlier [Coilcraft original](../../references/datasheets/coilcraft-xal7070.pdf) and its sourcing observations remain historical comparison evidence.

TI specifies the exact Murata reference part and describes about **35µF effective total capacitance at 5V** in its example. Two nominal 22µF parts do not guarantee 44µF in use. Effective capacitance at our setpoint, temperature and age remains open. [Murata's product search sheet](https://www.murata.com/en-global/api/pdfdownloadapi?cate=luCeramicCapacitorsSMD&partno=GRM32ER71E226KE15%23) identifies the L/K packaging variants; direct download returned a non-PDF response, so there is no local Murata original/hash. TI's retained original independently identifies the exact L part. Input MLCCs, bulk capacitance, bootstrap and soft-start parts still require exact MPN selection and bias/voltage review; output 25V parts must not be assumed suitable for an unresolved input surge.

## Reproducible voltage/current screen

Run `/usr/bin/python3 scripts/power_component_study.py`. [JSON results](../../reports/calculations/power-component-study.json) and the [26November execution log](../../reports/calculations/power-component-study-2026-11-26.log) preserve assumptions and all16 ripple corners. The original25November log remains historical; only DCR/loss metadata and candidate identification change in this replacement, not the chosen L/f sensitivity cases.

| Quantity | Calculated result | Limit of inference |
| --- | ---: | --- |
| Feedback divider, 74.2kΩ / 10kΩ | 5.052V nominal | Values proposed; exact resistor MPNs unselected |
| Reference 0.591–0.609V and ±0.1% resistor corners | 4.9675–5.1368V | Includes full-temperature reference range; excludes resistor TCR, unspecified feedback-current error, ripple and PCB drop |
| Allocated rail current plus 20% margin | 5.928A | Allocation, not a measured peak |
| Highest screened inductor peak / RMS current | 7.733A / 6.019A | Input 18.24–19.76V; nominal and stressed L/f values |
| Largest screened valley current | 5.159A | Below ILIM-1's 6A minimum valley threshold in this screen; not a full transient proof |
| Illustrative connector drop at 2.5A | 75mV | Ideal six equal parallel contacts each way at 90mΩ/contact; actual ground sharing/current qualification unresolved |
| Remaining drop/transient allowance to 4.75V after that connector example | 142mV | Arithmetic budget only; low example is already below CM5's preferred 4.9V level |

The stress case uses **400kHz** and **4.7µH × 0.8 × 0.7**. The extra20% frequency reduction and30% inductance reduction are chosen sensitivity checks, not manufacturer-guaranteed limits. TPS56838's500kHz setting and **30.1kΩ MODE / ILIM-1** are the starting configuration. An8A device label does not establish8A usable through this configuration, PCB or module socket. The high-side current-limit maximum is **17.25A**, above the new inductor's25°C17A/20%-drop reference current; short-circuit saturation, losses and protection behavior remain a separate review gate. Maximum screened25°C copper loss using15.5mΩ is approximately0.562W, before hot DCR and core loss.

[Amphenol's exact socket page](https://www.amphenol-cs.com/product/101642271001a1rlf.html) gives 90mΩ maximum contact resistance and 0.3A/contact catalogue current. The connector-drop calculation is not permission to exceed that current. CM5 higher-current mated-pair qualification remains open. [CM5 Release 4](../../references/datasheets/cm5.pdf) requires the supply including noise to remain above 4.75V and ideally above 4.9V.

## Input protection: DC proposal, transient gate remains open

The [eFuse datasheet](../../references/datasheets/tps2663.pdf), **SLVSE94G, June 2024**, Figure 9-2 / §9.2.2.6 uses **two external transistors**: Q1 blocks reverse current and Q2 rapidly discharges Q1's gate. The [rendered manufacturer figure](../../reports/sourcing/efuse-reference-figure.png) was visually checked. Its industrial 24V / 33V-OVP example is not suitable to copy unchanged into this 19V speaker.

**CSD19537Q3** is TI's reference Q1. Its [SLPS549B, November 2022 original](../../references/datasheets/csd19537q3.pdf) specifies 100V VDS, ±20V VGS and 14.5mΩ maximum RDS(on) at VGS=10V / 25°C. The eFuse electrical table permits gate drive down to 8.3V; use an appropriate conservative resistance/temperature bound rather than assuming the 10V figure everywhere. SOA and board-temperature qualification remain open.

**BSS138LT1G** is the working Q2 candidate. Its [BSS138LT1/D, Rev 15, September 2026 original](../../references/datasheets/onsemi-bss138lt1.pdf) specifies 50V VDS, ±20V VGS, 0.85–1.5V threshold and 50pF maximum Ciss at VDS=25V. TI asks for VDS≥15V, ±20V gate capability, threshold minimum≤3V and Ciss≤50pF. Capacitance at the actual lower operating drain voltage and resulting reverse-event timing still require checking; matching the 25V table alone does not close that gate. Nexperia BSS138P was considered and rejected for new selection because its [manufacturer page](https://www.nexperia.com/product/BSS138P) marks it **Not for Design In**. No obsolete-family substitute is silently accepted.

Proposed **independent** UVLO and OVP dividers (not the example's shared three-resistor string): UVLO 133kΩ/10kΩ; OVP 174kΩ/10kΩ. With ±0.1% resistors, 1.176–1.224V thresholds and ±150nA input leakage, calculated rising thresholds are **16.766–17.556V** and **21.571–22.590V** respectively. Divider currents exceed 20× specified leakage. These windows accept the adapter's 18.24–19.76V tolerance range before cable drop; brownout/hysteresis/voltage ratings and TCR remain to verify.

Use **4.02kΩ RILIM** as the working value: TI tabulates **4.185 / 4.5 / 4.815A** minimum / typical / maximum. An inverse-resistance ±0.1% adjustment screens approximately 4.181–4.820A, not an extra TI guarantee. The earlier 62.04W allocation at 18.24V draws 3.401A, or 4.082A with the chosen 20% margin. This is only a preliminary fit; actual loss, inrush and audio peaks must be checked. The upper limit exceeds the adapter's continuous 4.74A rating; TPS26631 also allows temporary pulse currents above its steady limit. Do not claim a hard 4.74A ceiling or complete adapter protection.

**OVP does not yet establish fast-transient protection.** TI lists up to **14µs** switch-turnoff delay under its specified threshold-overdrive test. A TVS that survives the normal 19.76V input can clamp above the amplifier's 26.4V and buck's 28V operating limits. Final TVS, protected-rail capacitance/damping, input fuse and socket remain TBD until the source/cable/transient envelope and device limits are coordinated. Do not copy SMCJ36CA or claim wrong-adapter/surge immunity. No additional certification target is introduced by this study.

## Remaining power work

Select the input connector/fuse/transient network, input capacitors, remaining buck passives, auxiliary 3V3 supply and switched peripheral rails. Check start/shutdown/recovery backfeed and enable sequencing, then run independent circuit review and later physical load, fault, stability and thermal tests. Native CM5 button control remains the working approach; adding these candidates does not freeze a detailed circuit.
