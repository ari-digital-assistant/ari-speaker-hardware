# Requirements baseline — 25 November 2026

**Scope clarification —27November2026:** this is the creator's personal prototype, with open-source Ari schematics for anyone who wishes to build their own. It is not being developed for sale. The practical target is one working speaker; the original independent electronics review, honest pin/power/audio checks and firmware-independent microphone cutoff remain. Commercial certification and production qualification are outside scope. Quantified performance/endurance conditions below are optional prototype test proposals, not additional creator-approved release requirements.


Authority: [original user brief](ORIGINAL_BRIEF.md). `Required` records the brief; `Proposed` records engineering interpretation awaiting acceptance. No row below represents a completed hardware test.

| ID | Requirement | Verification / Stage 1 disposition |
| --- | --- | --- |
| SYS-01 | Standalone network smart speaker; no mandatory cloud for base operation | Local boot, controls, playback, wake word and locally configured speech service with WAN disconnected; model/latency still to define |
| SYS-02 | Concurrent music, speech processing, network services and hardware control | Workload benchmark on exact OS/module; CM5 direction approved; no benchmark run |
| SYS-03 | Cloud/LAN inference allowed; powerful local LLM not required | No accelerator/PCIe LLM device in proposal |
| SYS-04 | Ari Android/Desktop, browser control, REST/WebSocket, optional HA | Standard Linux networking/GPIO/audio; API implementation belongs to separate software project |
| SYS-05 | Music, radio, Spotify Connect, Bluetooth and multi-room | Every local audible source must use the same final mono mix/AEC reference. Optional service/account/SDK requirements are separate from base cloud independence |
| CMP-01 | Prefer CM4 4GB RAM, 32GB eMMC, Wi-Fi/BT; evaluate CM5 | CM5104032 CM5 wireless / 4GB / 32GB direction approved 25 November 2026; CM4 original preference superseded by creator decision; carrier/power review pending |
| PCB-01 | Custom integrated carrier with protected power, regulators, amplifier, ports and recovery | Four layers proposed; official CM4IO v5 downloaded as reference, not an Ari design |
| MIC-01 | Four microphones, room coverage, beamforming, AEC, NS, VAD, Linux and duplex audio | ReSpeaker Flex circular is an equivalent XVF3800 candidate; manufacturer claims are not in-enclosure results |
| MIC-02 | Receive correct playback reference for every audible source | One 48kHz I2S clock domain with final mono data fanned to amp and XVF3800; verify physical clocks, framing and channel routing |
| PRI-01 | Genuine physical cutoff independent of application and mic firmware | Proposed interposer disconnects microphone VDD and all non-ground signals; electrical review and measurement required |
| PRI-02 | Prefer cutoff without loss of playback, amplifier or AEC reference | Flex core remains powered and reference remains connected; no new capture exists while microphones are off |
| PRI-03 | Hardware mute indicator cannot be overridden by software | Separate fixed red indicator powered through physical switch, upstream of software LED power control; sense is read-only through a buffer |
| PRI-04 | Separate software mute button | GPIO event can request capture mute; visually distinguish this from physical isolation |
| AUD-01 | Music quality broadly comparable to full-size Echo/Nest Audio | Prefer broad 360-degree horizontal coverage, creator instruction 25 November 2026; output coverage must be designed separately from microphone pickup. Quality and off-axis targets remain to measure; DMA105-4 not signed off |
| AUD-02 | Roughly 20–30W usable output | Provision ~25W electrical sine ceiling into nominal 4Ω; frequency-dependent acoustic limits may demand substantially less; output must be measured at stated THD |
| AUD-03 | Volume, EQ, clipping/excursion/thermal protection | Volume-dependent deep-bass reduction approved 25 November 2026; exact curve/limits require physical testing. Perform main mix/volume/EQ/HPF/limiter before AEC fork; amp hardware fault/thermal handling plus independent mute during startup |
| CTL-01 | Rotary encoder with push, Ari activation, software mute | GPIO quadrature/debounced switches; click interpretation in software |
| CTL-02 | CW louder, CCW quieter; 1/2/3 clicks pause/next/previous | GPIO mappings and click timeout to be set in software integration specification |
| CTL-03 | Physical mic switch, rear power switch, factory reset | Physical cutoff proposed; rear momentary power-button behavior approved 25 November 2026; exact circuit/timing pending; recessed reset action distinct from eMMC recovery |
| LED-01 | Individually addressable RGB ring around dial; configurable brightness/night mode | Provisional 24 LEDs, actual count follows mechanical work; 3.3-to-5V buffer, separate current-limited supply branch and local decoupling |
| LED-02 | Blue/listen, purple/process, green/speak, white/volume, red/mute, amber/error | Software meanings; physical red privacy indicator has separate hardware authority and stays visible in night mode |
| PWR-01 | One certified external AC/DC adapter; no internal mains | 26November creator preference: small wall adapter/cable arrangement; large90W brick default withdrawn. Research compact USB-C PD; exact rating/profile/certified UK source TBD |
| PWR-02 | Reverse, overcurrent, transient, inrush, filtering, brownout, thermal and sequencing protection | eFuse + external reverse FET; downstream OVP coordinated with amplifier; values not yet designed |
| PWR-03 | Maximum simultaneous CPU/audio/LED/USB budget; prefer fanless | Historical simultaneous allocation:62.04W input at30W continuous audio; not a measured90W requirement. Revised lighting/audio scenarios and compact60-65W-class/lower options under review; measured envelope and any operating caps remain to validate |
| PWR-04 | Graceful Linux shutdown | Normal button shutdown via CM5 native PWR_BUT/Linux integration and auxiliary gating; no battery backup. Automatically start when power returns after an outage, approved 25 November 2026; circuit/behavior testing pending |
| NET-01 | Wi-Fi-only networking plus Bluetooth, DC, internal recovery/debug; no Ethernet or external USB accessory host | Creator removed Ethernet and the original external-host requirement on 25 November 2026; Bluetooth remains required. Retain internally accessible programming/recovery connection; CM5 recovery pins, role and VBUS isolation require audit. No USB hub needed without a justified internal host use |
| RF-01 | Manufacturer antenna clearance and enclosure rules | External official antenna kit preferred; retain internal antenna no-metal region per selected CM5 datasheet; earlier CM4 geometry requires review |
| MEC-01 | Serviceable PETG prototype, acoustic sealing/isolation, heat/RF and radiator clearance | Discreet rear/underside electronics vents approved 25 November 2026; separate sealed acoustic chamber; aim for fanless cooling subject to testing; no arbitrary PCB/enclosure dimensions fixed |
| MEC-02 | Accurate drawings and STEP exports for subsequent enclosure design | Manufacturer reference STEP/DXF downloaded; Ari exports belong to Stage 3 after placement |
| MFG-01 | Documented footprints, assembly-supported parts, sourcing/alternatives and cost | Preliminary architectural BOM only; no full assembly eligibility/stock claim; all final MPN/footprint checks in Stage 2 |
| MFG-02 | Cost estimates at 1/5/10/100, target below prior £250 where practical | Previous totals withdrawn; [sourced coverage](../calculations/STAGE1_COST_COVERAGE.md) now models priced subsets/fees at1/5/10/100; complete delivered totals remainTBD |
| REV-01 | Editable design and independent professional review before manufacture | Stage gates in decision register; no manufacturing files released in Stage 1 |
| ENG-01 | Primary sources, Git, honest ERC/DRC, no unapproved installation/spend | Initial milestone committed; raw reference diagnostics retained including violations |

## Proposed acceptance conditions requiring confirmation

These are test proposals, not achieved specifications. A meaningful listening comparison should use the creator's chosen Echo/Nest generation, matched perceived loudness, identical placement and source material. Record bass reach, tonal balance, speech intelligibility, noise, distortion and off-axis response. Do not derive equivalence from amplifier wattage or a driver catalogue frequency range.

- Voice: assess 1m/3m/5m, four azimuths, quiet and music at 60/70/80dBA at 1m; record wake/recognition success and false activations over repeated phrases. Provisional goal ≥90% wake success at 3m with music at 70dBA; sample size and room conditions to agree.
- Music: first measure 50Hz–20kHz on/off axis, distortion at multiple SPLs and excursion-limited output. Agree bass target and maximum loudness **after** the first measurements; low-frequency extension must be specified together with SPL/THD.
- Electrical output: report 1kHz power into a non-inductive nominal 4Ω load at 0.1%, 1% and clipping, without equating any of them to full-band loudspeaker capability.
- Thermal: proposed 35°C external ambient, 24h normal mixed workload and bounded maximum-load tests, no thermal throttling under agreed normal workload; component junction/connector/plastic limits come from the final parts and measured thermal paths.
- Privacy: all four microphones electrically unable to capture in cutoff state, including alternate service power and hostile software attempts. Red indication must function with Linux halted and ring powered off. Target microphone rail <0.1V is a bench criterion pending the exact microphones' datasheet.

## Open questions

| ID | Question | Default proposal / effect |
| --- | --- | --- |
| OQ-01 | Which physical Echo/Nest model and listening loudness are the benchmark? | Keep acoustic acceptance open; do not buy drivers on an equivalence claim |
| OQ-02 | Must STT/TTS run entirely on the speaker without a LAN server, and at what latency? | Local wake/control plus LAN STT/LLM permitted by brief; benchmark a small on-device option before accepting that requirement |
| OQ-03 | Is mono music acceptable in one enclosure? | Approved 25 November 2026: mono output in a single enclosure. Driver count, amplifier and detailed audio path remain undecided |
| OQ-04 | Approve Flex plus privacy interposer rather than modifying an undocumented circular module? | Flex component change approved 25 November 2026; connector/clock/privacy verification remains; no bare XMOS integration |
| OQ-05 | Is a larger or two-way acoustic system acceptable if DMA105-4 falls short? | Two-way direction conditionally approved 25 November 2026, subject to sensible compact home-speaker size and cost checks; monitor-speaker size rejected. Exact drivers, dimensions and price remain open |
| OQ-06 | Rear momentary soft-power switch or maintained instant-cut switch? | Approved 25 November 2026: normal press on/clean shutdown; long hold forced off if stuck. Controller/circuit/timing pending |
| OQ-07 | Is outage hold-up needed? | Approved 25 November 2026: no battery backup in revision A. Power loss stops operation; normal power-button shutdown remains required. No shutdown hold-up capability established |
| OQ-08 | Settle compact power format/rating and complete sourced cost? | 90W-brick default withdrawn26November after creator objection; compact USB-C review pending; no final rating, performance reduction, budget increase or spending approved |
| OQ-09 | Preferred port orientation, maximum product envelope and ring/dial appearance? | Preferred overall maximum accepted 25 November 2026: 200H × 150W × 150D mm; aim smaller, discuss any required exceedance. Exact shape, fit and ring/dial appearance remain open |
| OQ-10 | Exact microphone hardware revision, schematic and MCLK requirements? | Technical blocker: obtain evidence or verify a sample before committing the carrier interface |

Questions are recorded together for review after completing the Stage 1 work; no purchases or supplier messages are authorized by this document.

26November2026 Stage1 acceptance: the creator considers the pending research questions suitably answered through primary/fallback alternatives. [Stage2 handoff](../review/STAGE2_HANDOFF.md) carries exact interface/privacy/performance checks forward. Original music/privacy goals and the obligation to supply a complete cost remain; no10W-only performance compromise, final65W qualification or spending is approved.
