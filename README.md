# Ari Speaker hardware

**A personal, open-source hardware prototype for Keith's own use.** It will not be sold as a product; the Ari schematics are intended to be shared so others can build their own. Work focuses on getting one working unit built, with sensible electrical checks, physical microphone privacy and the requested independent electronics review.

**Stage 1 — requirements and research: complete and creator-accepted on 26 November 2026, with primary and fallback approaches recorded. Stage 2 — schematic design: authorized and in progress. Detailed verification and complete prototype costing remain open work.**

A privacy-focused Linux smart speaker with a custom Compute Module carrier, room voice capture and music playback. This repository is an engineering prototype. An editable13-sheet Ari schematic draft now exists; its USB-C protection/source envelope and Flex interfaces have explicit unresolved holds. No PCB layout or manufacturing release exists. Independent electronics review and physical validation remain mandatory.

Start with the [Stage 1 closeout review](documentation/review/STAGE1_CLOSEOUT.md) and [cost coverage](documentation/calculations/STAGE1_COST_COVERAGE.md). The [Stage 1 decision packet](documentation/review/STAGE1_DECISION_PACKET.md) links the recommendation, cost limitations and gates before detailed schematic work. Read the [original brief](documentation/requirements/ORIGINAL_BRIEF.md) together with the creator's personal-prototype clarification above and in AGENTS.md.

Open the [Stage 2 draft review](documentation/stage2/SCHEMATIC_REVIEW.md) for the current KiCad project, checks, source evidence and unresolved work.

8 December 2026 bench bring-up: the purchased CM5 development kit boots Raspberry Pi OS Lite over Wi-Fi, and the Flex Circular-4 now exposes 48kHz/16-bit stereo USB playback and capture after its v1.0.4 firmware update. The creator heard a test tone and a boosted microphone recording through the temporary 4Ω/5W speaker. These are off-the-shelf bench results; music bandwidth/quality, AEC performance, physical microphone cutoff and the custom carrier remain unverified. [Bench evidence](reports/bench/2026-12-08/) and [firmware identity/checksum](references/firmware/reSpeaker-Flex/usb-c48k2ch-v1.0.4-source.json).

## Engineering documents

| Document | Contents |
| --- | --- |
| [Requirements](documentation/requirements/REQUIREMENTS.md) | Traceable requirements, proposed acceptance criteria and open questions |
| [System architecture](documentation/architecture/SYSTEM_ARCHITECTURE.md) | Carrier, Compute Module comparison, interfaces and reference design reuse |
| [Audio and privacy](documentation/architecture/AUDIO_AND_PRIVACY.md) | Complete proposed music/AEC path, clocking, electrical privacy alternatives and blockers |
| [Power and acoustics](documentation/calculations/POWER_AUDIO_ACOUSTICS.md) | Reproducible estimates, excursion warning, enclosure study and thermal limits |
| [Preliminary BOM](documentation/architecture/PRELIMINARY_BOM.csv) | Candidate MPNs, specifications, sources, packages, costs and sourcing limitations |
| [Cost model](documentation/calculations/COST_ESTIMATE.md) | Priced coverage at 1/5/10/100, explicit unknowns and fee assumptions |
| [Decision register](documentation/decisions/DECISION_REGISTER.md) | Proposed choices and approval status |
| [Risk register](documentation/review/RISK_REGISTER.md) | Engineering risks, owners, mitigations and release gates |
| [Validation plan](documentation/testing/VALIDATION_PLAN.md) | Bench feasibility work and later bring-up, including equipment needs |
| [Mechanical constraints](mechanical/README.md) | Available manufacturer CAD, acoustic volumes and enclosure constraints |
| [Toolchain report](reports/tooling/TOOLCHAIN.md) | Actual KiCad 10.0.8 GUI/CLI observations, warnings and reference-only ERC/DRC results |
| [Reference index](references/README.md) | Primary sources, local copies, immutable firmware references and integrity checks |

## Reproduce the research calculations

```sh
/usr/bin/python3 scripts/engineering_calculations.py
/usr/bin/python3 scripts/cost_estimate.py
/usr/bin/python3 scripts/reference_inventory.py
/usr/bin/python3 scripts/check_stage1.py
```

These scripts use the existing Python standard library. `scripts/extract_pdf_text.swift` uses installed macOS PDFKit. No additional dependencies were installed. To repeat the **reference-only** KiCad diagnostics, run `/usr/bin/python3 scripts/check_toolchain.py`; its outputs belong in `reports/tooling`, never `manufacturing/`.

## Current recommendation

Stage 1 acceptance covers the researched architecture and alternatives. The [Stage 2 handoff](documentation/review/STAGE2_HANDOFF.md) records the digital playback route, the Flex USB/headphone-to-analogue-amplifier fallback and the physical microphone interposer. Waiting for Seeed confirmation is not a condition of completing Stage 1. This acceptance does not establish missing electrical facts or a complete cost.

Use the approved CM5 wireless 4GB/32GB (CM5104032) component direction, subject to carrier/power/thermal verification. The remaining architecture is provisional: a dedicated 48kHz I2S music path to a TI TAS5805M in mono PBTL; a ReSpeaker Flex circular array with a custom microphone isolation interposer; and a compact USB-C PD wall-adapter direction under review, with final rating/input circuitry still to determine. A bass/midrange driver plus tweeter is now conditionally approved, subject to compact home-speaker size and cost checks; exact parts and dimensions remain open. The original DMA105-4/PR combination is a useful acoustic evaluation baseline, but is **not accepted as meeting the music-quality requirement**. The bass model predicts excursion limits well before a continuous 25W full-band signal is safe.

The creator approved the ReSpeaker Flex component change, rear power-button behavior, mono output from a single unit and CM5 wireless 4GB/32GB on 25 November 2026. CM4-based reference circuits and calculations remain historical research; the earlier CM5 allocation led to a90W proposal, but on26 November2026 the creator objected to its size/capacity. That large-brick recommendation is withdrawn as the default; the compact USB-C power envelope is being reassessed. The mono approval does not select the amplifier or detailed audio circuit; the later conditional two-way approval sets a driver direction subject to size and cost checks. The power button will turn on or request a clean shutdown on a normal press, with a long hold for forced off if the system hangs. Component interfaces, detailed circuits and other architectural choices still require verification/approval as applicable. The previous cost model has been withdrawn because its allowances were not adequately sourced; total project cost is currently TBD. The creator has purchased the development-kit/Flex bench setup described above; the assistant has not placed an order, uploaded a design to a manufacturer or pushed remote Git changes.

Battery backup is excluded from revision A by creator decision on 25 November 2026. Normal button shutdown remains required; power loss stops operation.

The external USB accessory port is omitted by creator approval on 25 November 2026. Programming/recovery remains accessible inside the enclosure; no USB hub is included without an identified internal host need.

Networking is Wi-Fi only by creator decision on 25 November 2026; Bluetooth remains required. No Ethernet socket or magnetics are included in the carrier baseline.

Preferred overall enclosure maximum: **200mm high × 150mm wide × 150mm deep**, accepted 25 November 2026; aim smaller and discuss any necessary exceedance. Exact fit, cooling and acoustics remain to verify.

Sound should ideally cover listeners all around the speaker (creator preference, 25 November 2026). Driver count and radial/waveguide arrangement remain to evaluate within the size and cost constraints.

Costing approach agreed 25 November 2026: settle the coherent provisional parts/chip selection, present the complete prototype cost, then consider adjustments with the creator. Routine component research proceeds within the accepted product constraints. No hard £250 ceiling or spending approval is established.

Current technical selection work: [CM5 reference/power/control update](documentation/architecture/CM5_POWER_AND_CONTROL.md) and [compact ND105-4 bass study](documentation/calculations/COMPACT_BASS_STUDY.md). The official CM5IO archive is retained; native CM5 power-button support replaces the separate controller in the working BOM. Full prototype cost remains unresolved; live supplier observations are retained separately from quotations.

Power support selection now includes a [component study](documentation/calculations/POWER_COMPONENT_STUDY.md) and [expanded candidate list](documentation/architecture/POWER_COMPONENT_CANDIDATES.csv). Voltage/current arithmetic passes its stated screens; transient protection, thermal behavior and remaining supply/gating parts still require work. This proceeds independently of the submitted Seeed microphone inquiry.

[Auxiliary supplies and amplifier support](documentation/architecture/AUXILIARY_POWER_AND_AMPLIFIER.md) now include working switch/supervisor/LDO/buffer candidates and exact reference passives. The proposed mono output uses TI's pre-filter PBTL arrangement with two inductors; actual filter bias/current, crossover load, shutdown transitions and complete sourcing remain open.

26November selection update: stocked Bourns inductors replace the earlier converter/amplifier candidates. The [current LED-ring proposal](documentation/architecture/LED_RING_SELECTION.md) selects WS2812B-2020-V6 plus TXU0101DCKR, with manufacturer-table timing calculations and live supplier evidence. These do not establish a complete prototype cost or physical validation.

Current power direction: [compact wall-adapter/USB-C review](documentation/architecture/COMPACT_USB_C_POWER.md). The90W request was not approved; no replacement rating or performance reduction is approved.

[USB-C input proposal](documentation/architecture/USB_C_INPUT_PROPOSAL.md): autonomous negotiation, detach-safe gating, smaller protection comparison, cable requirements and loss-aware sizing. No replacement rating approved.

## Reproduce the Stage 2 draft

```sh
python3 scripts/build_stage2_schematic.py
python3 scripts/run_stage2_checks.py
python3 scripts/check_stage2_netlist.py
```

The generator rewrites the editable draft sheets. Preserve manual edits before regenerating. Each KiCad check run is retained separately, including nonzero ERC reports. These are review artifacts, not manufacturing outputs.

27November2026: [USB-C circuit continuation](documentation/stage2/USB_POWER_REVIEW.md) replaces the open worksheet with a default-inhibited path, programming interlock and discharge resistors. ERC is7 documented manufacturer-prescribed connection findings, with no exclusions. The [Seeed reply review](documentation/sourcing/SEEED_REPLY_REVIEW_2026-11-27.md) records3.3V microphone power, unused GPIOs and host-master confirmation while retaining MCLK/framing/routing and missing-drawing holds. Stage2 and complete costing remain in progress.

## Licence

[GPL-3.0](LICENSE), except `hardware/libraries/RPiReference.kicad_sym`, which is Raspberry Pi Ltd's official CM5 symbol from the CM5IO design files and stays under Raspberry Pi's terms.
