# Stage 2 schematic draft review

26 November 2026. **Schematic design authorized and in progress. This first editable draft is incomplete and must not be assembled.** Stage 1 remains accepted. Routing/manufacturing and spending are not authorized. The creator will paste any Seeed reply; no reply is assumed and no further inquiry has been sent.

## Review artifacts

- [KiCad project](../../hardware/mainboard/Ari-Speaker.kicad_pro) and [root schematic](../../hardware/mainboard/Ari-Speaker.kicad_sch): 11 editable hierarchical sheets, 169 symbol units / 168 unique references.
- [Current review PDF](../../reports/stage2/checks/20261126T101131615274/Ari-Speaker-review.pdf) and [rendered pages](../../reports/stage2/checks/20261126T101131615274/rendered).
- [Exported KiCad netlist](../../reports/stage2/checks/20261126T101131615274/Ari-Speaker.xml), [raw ERC](../../reports/stage2/checks/20261126T101131615274/erc.json) and [commands/stdout/stderr](../../reports/stage2/checks/20261126T101131615274/commands.json).
- [Connectivity cross-check](../../reports/stage2/checks/20261126T101131615274/connectivity-review.json): all 826 intended pin dispositions agree with KiCad's exported nets, including explicit NCs. This checks drawing/export integrity, not whether the intended circuit is correct.
- [Pin/net review table](../../reports/stage2/pin-net-review.csv), [drawn component inventory](DRAFT_SCHEMATIC_BOM.csv) and [DC arithmetic screens](../../reports/stage2/circuit-screens.json).

All11 current PDF pages were rendered and visually inspected; the [visual-review record](../../reports/stage2/checks/20261126T101131615274/visual-review.json) records the PDF/page hashes and scope.

The generator uses existing Python and KiCad10.0.8. Regeneration rewrites sheets; preserve manual edits first. `run_stage2_checks.py` creates a separate timestamped directory for every run. Earlier faulty drafts and genuine nonzero ERC reports remain identifiable by their earlier directories; use only the current linked draft for review. There is no Ari PCB or DRC result.

## Drawn sections and boundaries

| Sheet | What is drawn | What is still open |
| --- | --- | --- |
| 01 CM5 | Official CM5IO module symbol, all200 pin dispositions, power/ground, GPIO, native button, internal USB host and separate recovery pair | OS pinmux/clock roles, connector/ESD details, decoupling/connector current and footprint assembly review |
| 02 converter | TPS56838, inductor, feedback/bootstrap/filter components; separate amplifier auxiliary3.3V | Loop/effective capacitance/thermal review; EN divider is not final PD UVLO coordination |
| 03 domains | TPS22975 peripheral gate, LM66100 Flex reverse blocker, TPS3808 host rail supervisor | Inrush/branch faults and actual Flex service-power behavior; supervisor delay is not an arbitrary-collapse guarantee |
| 04 audio domains | Shared host I2S, TXU0104 amp isolation, isolated I2C, buffered fault status | Flex I2S port is logical only; actual pads/MCLK/directions and Flex-side isolation remain HOLD |
| 05 amplifier | TAS5805M mono PBTL with two-inductor pre-filter topology, bootstraps, internal bypasses and address strap | PBTL DSP/register startup, gain/fault behavior, decoupling sufficiency, load/crossover, effective filter L/C and EMI |
| 06 controls | Encoder, ordinary buttons, native CM5 power button, shifted LED data | Exact switch/encoder footprints, debounce, firmware behavior and wiring protection |
| 07 ring | 24 WS2812B-2020-V6 symbols and local bypass capacitors | Exact footprint, actual current/waveform and physical ring placement; drawing rows do not define its shape |
| 08 privacy | Public24-pin FPC table transcription,11 isolated non-ground signal paths, switched mic supply, separate red indicator and one-way status buffer | Exact connectors/orientation/revision, physical4PDT MPN/contact sequence, mic voltage, every-path/backfeed and reconnect testing |
| 09 privacy power | Reverse-blocking OR and hardware-enabled3.3V supply for privacy isolation/status circuitry | Source reachability during service power, leakage, reverse transients, ramp/fault tests and low-voltage behavior |
| 10 USB-C | Controller/eFuse pin map, provisional bypasses and deliberately open load-gating boundary | Contract/attachment gating, NVM programming interface/image, discharge, TVS/ESD/fuse, USB-C receptacle, current/inrush/OVP values and source-load envelope |

The USB-C raw input is **not connected** to `PD_GATED_VBUS_PENDING`; the eFuse enable is pulled low. This is an explicit unfinished circuit, not a usable supply. Its HOLD cannot be cleared by a clean ERC or a netlist check.

The analogue-input amplifier fallback is recorded in the [accepted handoff](../review/STAGE2_HANDOFF.md), not silently wired into the digital-input TAS5805M. Do not connect Flex headphone or Class-D speaker output to that digital amplifier input. A separate analogue-input schematic and measured playback/AEC qualification are required if selecting the fallback.

## Source checks and provenance

The preserved [official CM5IO reference](../../references/reference-designs/cm5io-upstream) supplies the embedded module symbol and connector-footprint starting point. Its symbol namespace alone changes to `RPiReference`; its original files and notices remain unchanged. The new Ari circuit sheets are a draft adaptation, not an official Raspberry Pi design or validated reference clone. Both original CM4IO and CM5IO extractions pass byte comparisons to their retained archives. Only project-local library tables are created.

| Manufacturer source retained/reviewed | Relevant checks |
| --- | --- |
| CM5 datasheet Release4 / build19November2026; official CM5IOrev2 | Module pin numbers, power/reference selection, native power/recovery and internal host pair |
| TI TPS56836/37/38 SLVSGM3B, January2024 | RPA pin table, EN6V absolute limit, bootstrap and feedback; raw20V is not connected to EN |
| TI TPS7A20 SBVS338H, July2024 | DBV IN/GND/EN/NC/OUT map; effective output capacitance still a selection/qualification requirement |
| TI TPS22975 SLVSDD0B, September2017; TPS3808 SBVS050N, August2026 | Peripheral pins/EP and supervisor pins/reset pull-up; TPS22975 does not supply reverse or overcurrent protection |
| TI TXU0104 SCES937B, February2025; TXU0101 SCES940A, May2024 | Exact PW/DCK map, forward paths, OE and both supply domains |
| TI TAS5805M SLASEH5D, November2020 | Figure8-9:26+23 join before L501;17+20 before L502; all four bootstrap paths; Table7-5:4.7k address strap for0x2C |
| TI TMUX1574 SCDS391C, December2019 | PW map, SEL/D/S routing and EN high=all-off; external100k pull-up, not the internal EN pull-down, establishes default isolation |
| Worldsemi WS2812B-2020-V6 printedV1.4, page2 | Visually checked **1DO /2GND /3DI /4VDD**; do not reuse the first generator draft's erroneous LED pin assignment |
| TI LM66100 SLVSEZ8A, June2019 | DCK pins; CE tied to OUT for reverse comparator; ST may be grounded if unused.1.5A rating is not proof of adequate Flex inrush/voltage margin |
| TI SN74LVC1G04 SCES214AF, October2025 | DBV1NC/2A/3GND/4Y/5VCC; power-off and threshold qualification remains |
| STUSB4500 DS12499 Rev8, November2022 | Primary web-reviewed pin table/PD behavior; original local PDF/hash still unavailable, disclosed in the [input study](../architecture/USB_C_INPUT_PROPOSAL.md) |
| TI TPS25947 SLVSFC9C, May2026 | RPW map and exact470A variant; no old TPS26631 resistor values adopted |

Original source URLs and downloaded-file SHA256s are in [sources](../../references/sources.json) and [inventory](../../references/inventory.json). The newly retained LM66100 PDF hash is `83c17370a97b85ecebe20605da0b955d4ff6f9a474e9692b611a6685d7ad0f00`; SN74LVC1G04 is `c28f9d8af54478823d2eb6f8eb2f9f6b691ee4f9f8beef8aac8f987f3110a79d`. Source review is not independent pin/footprint certification. The encoder uses functional terminal names; the4PDT privacy switch deliberately has semantic terminals and no invented manufacturer pin numbers.

DC screens give nominal5.052V converter output, nominal3.6066V at the EN divider with20V input, and nominal3.0V rail-good high. Each calculation records assumptions/exclusions. These are arithmetic, not circuit simulations, measured rail limits or validated power sequencing.

## Every current ERC finding

Observed command exit **5:17 findings,9 errors and8 warnings,0 exclusions**. No exclusions or rule overrides were added to the minimal Ari project. KiCad's default ignored categories remain disclosed in the raw JSON: single global labels, four-way junctions, simulation-model issues and footprint-filter checks. `--severity-all` does not enable ignored categories; do not describe this as exhaustive electrical checking. Footprints and simulation are explicitly unfinished work.

| Finding / count | Exact disposition |
| --- | --- |
| `PD_CFG_SCL`, `PD_CFG_SDA` isolated labels /2warnings | **Open:** programming connection/pull-ups and supply-domain arrangement not drawn |
| `PD_ALERT_N`, `PD_VBUS_EN_N`, `PD_OK3_N`, `PD_DISCH`, `PD_ATTACH_N` isolated labels /5warnings | **Open:** control/discharge/status endpoints in the incomplete input worksheet; POWER_OK3 cannot be the lone detach-safe enable |
| `EFUSE_FAULT` isolated label /1warning | **Open:** fault destination/pull-up/status behavior undecided |
| U101 pin77 power not driven /1error | **Open:** KiCad does not propagate power-output semantics through passive L201; upstream input is also deliberately unfinished. No flag added to imply a qualified source |
| U301 pins7/8 output-to-output /1error | **Topology justified, retained:** TPS22975's two VOUT pins connect to the same peripheral rail per device pin table/application circuit; not two unrelated supplies |
| U501 pins23/26 and17/20 output-to-output /2errors | **Topology justified, retained:** exact TI Figure8-9 PBTL pairing. Requires correct register/DSP configuration before PDN release and load/thermal verification; not arbitrary output paralleling |
| D701 pin2 ground not power-driven /1error | **Open:** ground is wired but external power-entry/source semantics are unfinished; no blanket PWR_FLAG added |
| U901/U902 pin6 output-to-output /1error | **Topology justified, retained:** LM66100 manufacturer reverse-blocking OR application with each CE tied to common OUT; not direct unprotected supply paralleling. Reverse-current/leakage/fault qualification remains |
| U1001 pin7 input not driven /1error | **Open:** programming host/clock endpoint not implemented |
| U1001 pin24 raw input and U1002 pin5 gated input not power-driven /2errors | **Open:** passive external power boundary and deliberate missing contract-qualified gate. Resolve actual entry topology before adding any accurate power-source markers |

The first check had24 findings, including real missing amplifier connections caused by the generator omitting shared body-style symbol pins. Those drawing faults are corrected; the later netlist comparison includes these pins. Earlier nonzero reports are preserved, not overwritten or recast as passes.

## Remaining work before Stage 2 completion

Resolve the USB-C worksheet and source-load rating; qualify the Flex clock/pad/isolation boundary or implement and qualify the accepted analogue fallback; select real privacy switch/FPC parts; finish passive/connector/footprint selections, decoupling and fault sequencing; develop the crossover from actual driver/load data; finish thermal/mechanical/RF placement constraints and schematic-derived costing. Then review the complete schematic and every ERC finding before seeking the Stage2-to-routing decision.

The [draft BOM](DRAFT_SCHEMATIC_BOM.csv) records168 drawn references with explicit missing MPNs, packages, sources and costs. U101 represents the module plus two socket interfaces, not one assembly placement; SW801 is a functional placeholder. Purchased Flex/driver/charger, complete crossover, enclosure, wiring, service/programming fixtures and assembly quantities are not all represented by this draft. The old priced subset is not a new complete quote. No complete prototype cost or spending approval is claimed.

Physical tests, sound quality, AEC, microphone privacy, electrical safety, regulatory compliance and independent professional review: **not performed**. The red LED reflects the mechanical mute selection; it is not proof against a failed switch or component. Every-path privacy tests and the applicable fault model remain mandatory.
