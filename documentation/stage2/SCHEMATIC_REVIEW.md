# Stage 2 schematic draft review

27 November 2026. **Schematic design authorized and in progress. Draft0.2.2 is incomplete and must not be assembled.** Stage1 remains accepted. Routing/manufacturing and spending are not authorized. The [Seeed reply review](../sourcing/SEEED_REPLY_REVIEW_2026-11-27.md) records firm statements, conditional wording and the missing FPC attachment; no further inquiry has been sent.

## Review artifacts

- [KiCad project](../../hardware/mainboard/Ari-Speaker.kicad_pro) and [root schematic](../../hardware/mainboard/Ari-Speaker.kicad_sch): 13 editable hierarchical sheets,194 symbol units including3 virtual source markers /190 physical component references.
- [Current review PDF](../../reports/stage2/checks/20261127T184805218806/Ari-Speaker-review.pdf) and [rendered pages](../../reports/stage2/checks/20261127T184805218806/rendered).
- [Exported KiCad netlist](../../reports/stage2/checks/20261127T184805218806/Ari-Speaker.xml), [raw ERC](../../reports/stage2/checks/20261127T184805218806/erc.json) and [commands/stdout/stderr](../../reports/stage2/checks/20261127T184805218806/commands.json).
- [Connectivity cross-check](../../reports/stage2/checks/20261127T184805218806/connectivity-review.json): all874 physical-component pin dispositions agree with KiCad's exported nets, including explicit NCs. This checks drawing/export integrity, not whether the intended circuit is correct.
- [Pin/net review table](../../reports/stage2/pin-net-review.csv), [drawn component inventory](DRAFT_SCHEMATIC_BOM.csv) and [DC arithmetic screens](../../reports/stage2/circuit-screens.json).

All13 current PDF pages were rendered and visually inspected; the [visual-review record](../../reports/stage2/checks/20261127T184805218806/visual-review.json) records the PDF/page hashes and scope.

The generator uses existing Python and KiCad10.0.8. Regeneration rewrites sheets; preserve manual edits first. `run_stage2_checks.py` creates a separate timestamped directory for every run. Earlier faulty drafts and genuine nonzero ERC reports remain identifiable by their earlier directories; use only the current linked draft for review. There is no Ari PCB or DRC result.

## Drawn sections and boundaries

| Sheet | What is drawn | What is still open |
| --- | --- | --- |
| 01 CM5 | Official CM5IO module symbol, all200 pin dispositions, power/ground, GPIO, native button, internal USB host and separate recovery pair | OS pinmux/clock roles, connector/ESD details, decoupling/connector current and footprint assembly review |
| 02 converter | TPS56838, inductor, feedback/bootstrap/filter components; separate amplifier auxiliary3.3V | Loop/effective capacitance/thermal review; buck EN is clamped during eFuse startup by sheet11; dynamic qualification remains |
| 03 domains | TPS22975 peripheral gate, LM66100 Flex reverse blocker, TPS3808 host rail supervisor | Inrush/branch faults and actual Flex service-power behavior; supervisor delay is not an arbitrary-collapse guarantee |
| 04 audio domains | Shared host I2S, TXU0104 amp isolation, isolated I2C, buffered fault status | Flex I2S port is logical only; host clock direction confirmed by Seeed; actual pads/MCLK/framing/channel routing and Flex-side isolation remain HOLD |
| 05 amplifier | TAS5805M mono PBTL with two-inductor pre-filter topology, bootstraps, internal bypasses and address strap | PBTL DSP/register startup, gain/fault behavior, decoupling sufficiency, load/crossover, effective filter L/C and EMI |
| 06 controls | Encoder, ordinary buttons, native CM5 power button, shifted LED data | Exact switch/encoder footprints, debounce, firmware behavior and wiring protection |
| 07 ring | 24 WS2812B-2020-V6 symbols and local bypass capacitors | Exact footprint, actual current/waveform and physical ring placement; drawing rows do not define its shape |
| 08 privacy | Public24-pin FPC table transcription,11 isolated non-ground signal paths, Seeed-confirmed3.3V mic supply and test points, separate red indicator and one-way status buffer | Exact connectors/orientation/revision, physical4PDT MPN/contact sequence, every-path/backfeed and reconnect testing |
| 09 privacy power | Reverse-blocking OR and hardware-enabled3.3V supply for privacy isolation/status circuitry | Source reachability during service power, leakage, reverse transients, ramp/fault tests and low-voltage behavior |
| 10 USB-C | Controller and eFuse, source/ground markers, candidate UVLO/OVLO/current/slew values | Exact receptacle/fuse/TVS/CC-ESD, transient/source-load qualification and final power rating |
| 11 permit | Default-inhibiting transistor, DNP run link, dedicated service LDO and buck startup clamp | Verified NVM, bias/temperature/leakage, startup/fault sequencing and order suffix/footprint review |
| 12 service | Separate programming header/pull-ups/reset, both series discharge paths and fault testpoint | Exact fixture/connector, pulse-rated resistor MPNs and discharge/programming qualification |

Raw VBUS now connects to eFuse IN; Q1101 inhibits its enable by default. **R1101 remains DNP**, preventing the controller from enabling the main loads until its NVM/source setup is verified and the link is deliberately fitted. This resolves the previously open power-path connection but does not establish a usable/released design. The [power review](USB_POWER_REVIEW.md) documents the circuit,72 idealized state checks, tolerance calculations, current-envelope conflict and raw-side transient/protection holds.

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
| STUSB4500 DS12499 Rev8, November2022 | Original PDF now retained from ST regional host; DS12499Rev8 confirmed; see [power review](USB_POWER_REVIEW.md) for hash and gating/discharge evidence |
| TI TPS25947 SLVSFC9C, May2026 | RPW map,470A variant, voltage/current/slew bounds and AUXOFF; no old TPS26631 resistor values adopted |
| TI TPS709 SBVS186H, July2021; onsemi MMBT3904LT1/D Rev15, September2026 | Service LDO pin map/float-enabled EN and inhibit transistor1B/2E/3C |
| Nexperia BAT54H v4,8October2024 | Primary web-reviewed1K/2A startup diode; local PDF403 and full-temperature qualification gap retained |
| Seeed reply27November; Infineon IM69D130 Rev1.0,19December2017 | MIC_VDD3.3V, reserved GPIOs, host clock direction; English microphone voltage/timing/thermal limits reviewed |

Original source URLs and downloaded-file SHA256s are in [sources](../../references/sources.json) and [inventory](../../references/inventory.json). The newly retained LM66100 PDF hash is `83c17370a97b85ecebe20605da0b955d4ff6f9a474e9692b611a6685d7ad0f00`; SN74LVC1G04 is `c28f9d8af54478823d2eb6f8eb2f9f6b691ee4f9f8beef8aac8f987f3110a79d`. Source review is not independent pin/footprint certification. The encoder uses functional terminal names; the4PDT privacy switch deliberately has semantic terminals and no invented manufacturer pin numbers.

DC screens give nominal5.052V converter output, nominal3.6066V at the EN divider with20V input, and nominal3.0V rail-good high. Each calculation records assumptions/exclusions. These are arithmetic, not circuit simulations, measured rail limits or validated power sequencing.

## Every current ERC finding

Observed command exit **5:7 errors,0 warnings,0 exclusions**. Every current finding is a documented manufacturer-prescribed connection. No exclusions or rule overrides were added. KiCad's default ignored categories remain disclosed in the raw JSON: single global labels, four-way junctions, simulation-model issues and footprint-filter checks. `--severity-all` does not enable ignored categories; this is not exhaustive electrical checking or physical validation.

| Current finding / count | Exact engineering justification and remaining limit |
| --- | --- |
| U301 pins7/8 output-to-output /1 | Both TPS22975 VOUT terminals are the same output rail per pin table/application circuit. Branch/inrush/current/thermal qualification still required |
| U501 pins23/26 and17/20 output-to-output /2 | Exact TI Figure8-9 pre-filter PBTL pairings. Correct DSP/register setup before PDN release and load/thermal tests remain mandatory |
| U901/U902 pin6 output-to-output /1 | LM66100 manufacturer reverse-blocking OR configuration, each CE tied to common OUT. This is not direct unprotected supply paralleling; reverse/leakage/fault qualification remains |
| U302/U901/U902 pin5 ST versus ground source flag /3 | TI SLVSEZ8A pin-function table explicitly instructs grounding ST when unused. These three unused open-drain status pins are intentionally grounded. New findings become visible after accurate ground-source annotation; no pin type or rule was changed to hide them |

All13 previously open findings have been addressed in the drawing: programming SCL/SDA/ALERT now have a dedicated header and pull-ups; VBUS_EN drives the permission circuit; DISCH has its current-limiting path; fault has a pull-up/testpoint; unused POWER_OK3/ATTACH are explicitly NC in the selected one-path mode; eFuse input now has an actual connection; external raw/ground and post-inductor5V source locations have explicit power markers. The markers describe source semantics, not qualified voltage/safety.

The prior17 findings included4 prescribed parallel-connection findings which remain. Adding the ground-source marker exposes3 further prescribed ST-to-ground findings, producing7 rather than4. No report is described as clean or ERC-passed. The initial24 findings, including actual generator connection errors, and later17-finding drafts remain preserved in earlier check directories. The current exported connectivity check also verifies that R1101 is still DNP.

## Remaining work before Stage 2 completion

Qualify input protection/connector parts, verified NVM and the source-load rating; qualify the Flex clock/pad/isolation boundary or implement and qualify the accepted analogue fallback; select real privacy switch/FPC parts; finish passive/connector/footprint selections, decoupling and fault sequencing; develop the crossover from actual driver/load data; finish thermal/mechanical/RF placement constraints and schematic-derived costing. Then review the complete schematic and every ERC finding before seeking the Stage2-to-routing decision.

The [draft BOM](DRAFT_SCHEMATIC_BOM.csv) records190 physical component references (including the DNP run link; source markers excluded) with explicit missing MPNs, packages, sources and costs. U101 represents the module plus two socket interfaces, not one assembly placement; SW801 is a functional placeholder. Purchased Flex/driver/charger, complete crossover, enclosure, wiring, service/programming fixtures and assembly quantities are not all represented by this draft. The old priced subset is not a new complete quote. No complete prototype cost or spending approval is claimed.

Physical tests, sound quality, AEC, microphone privacy, electrical safety, regulatory compliance and independent professional review: **not performed**. The red LED reflects the mechanical mute selection; it is not proof against a failed switch or component. Every-path privacy tests and the applicable fault model remain mandatory.
