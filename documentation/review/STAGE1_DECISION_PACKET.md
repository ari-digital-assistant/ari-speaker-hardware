# Stage 1 — creator decision packet

25 November 2026. **Research/repository setup complete for review. ReSpeaker Flex component change, rear power-button behavior, mono output and CM5 component direction approved; other decisions pending. Stage 2 has not started.**

The concept is technically plausible with changes, but the original suggested parts do not yet form a verified music-quality, firmware-independent-privacy design. The recommendation below is deliberately conditional on explicit interface/privacy and acoustic checks. No electrical prototype has been tested, no purchases made and no manufacturing release created.

## Proposed architecture and decisions

| Decision | Recommendation | What you are choosing |
| --- | --- | --- |
| Compute platform | **Approved: CM5 wireless, 4GB RAM / 32GB eMMC**, CM5104032 | Extra processing headroom for about £9 advertised module premium including VAT. CM5 reference, pinout, workload, power/cooling and sourcing checks remain open |
| Main audio path | **Mono output approved 25 November 2026.** 48kHz I2S → TAS5805M PBTL and the initial electrical ceiling remain proposals, subject to speaker limits | All sound sources share one final mix/EQ/volume/protection path and synchronous AEC reference. Music bypasses the microphone module's DAC/speech pipeline |
| Microphone and privacy | **ReSpeaker Flex circular, without XIAO, plus custom microphone isolation interposer** | Spend some board/connector effort to disconnect mic power and every signal physically, while keeping Flex core, playback reference and music powered. Stock circular-board mute is not sufficient evidence of the required guarantee |
| Power | **Compact wall adapter; USB-C PD/rating under review** |26November creator objection withdraws large90W brick default. Historical simultaneous-load calculation is not measured demand; establish operating envelope, negotiate contract and recheck protection before commitment |
| Acoustics | **Conditionally approved: bass/midrange driver plus tweeter in a compact home speaker** | Must avoid monitor-speaker size; overall envelope and sourced cost need checking before exact parts are settled. Preferred overall maximum 200H × 150W × 150D mm, aim smaller; broad all-around coverage preferred. Actual fit and acoustic performance unvalidated |
| Normal power-off | **Behavior approved 25 November 2026:** rear pushbutton; normal press turns on or requests a clean shutdown, long hold forces off if stuck | Detailed controller/circuit/timing still need engineering; approval does not include an outage-backup decision |
| Board arrangement | **Four-layer integrated carrier**, controls board and privacy interposer; keep bought XVF3800 processor/array module for revision A | Daughterboards are justified by acoustics/privacy/mechanics. No enclosure/PCB dimensions frozen; six layers allowed if routing/thermal review requires them |
| Budget | **Select coherent provisional parts, then present the complete sourced prototype cost** | Creator will consider adjustments after seeing that cost. No hard ceiling or increased budget accepted; previous allowance model withdrawn |

Record decisions against [ADR-001–016](../decisions/DECISION_REGISTER.md). Approving the architecture does not close the technical evidence gaps or authorize purchases.

## The two major findings

**Privacy:** manufacturer documents describe the original ReSpeaker's microphone-mute control as host-writable and current firmware allows button behavior changes. This does not prove that its mute circuitry is ineffective; it means the published evidence does not establish your firmware-independent guarantee. Flex separates microphones from their processor using an FPC, exposing a potentially auditable isolation boundary. The proposed switch must interrupt mic VDD, isolate all other signals to prevent backfeed, and drive a separate red indicator independently of software. Exact board documentation, circuit review and raw-channel/rail measurements are mandatory. See [audio and privacy](../architecture/AUDIO_AND_PRIVACY.md).

**Music:** a 35W driver thermal rating does not make 25W bass safe. The DMA105-4 has 2.5mm linear excursion. The preliminary model predicts >4mm with a 60Hz high-pass in the candidate boxes at 10Vrms (nominal 25W/4Ω). A PR improves tuning but does not remove this excursion limit. Keep bass output limited or choose a more capable acoustic system. No calculated curve establishes Echo/Nest equivalence. See [calculations](../calculations/POWER_AUDIO_ACOUSTICS.md).

## Cost status — previous estimate withdrawn

Total project cost is **TBD**. The previous £647/£447/£399/£314 totals and their contingency figures came from insufficiently sourced allowances and have been withdrawn. They must not be used for budget approval or purchase decisions. See the [current cost status](../calculations/COST_ESTIMATE.md).

The microphone modules were checked like-for-like: Seeed advertised both the original bare circular XVF3800 and Flex Circular-4 without XIAO at US$54.90 each on 25 November 2026. This establishes no module-price premium, but not a UK delivered price or the cost of the cutoff circuit.

## Technical blockers before detailed circuit commitment

CM5 selection adds an explicit carrier-reference/pinout, connector, clock, recovery and power/thermal review. CM4-based calculations and contact counts below remain earlier research, not verified CM5 requirements.

1. Confirm exact Flex hardware revision, FPC mapping/orientation, all microphone power paths, MEMS parts, 48kHz slave clocks and **MCLK arrangement**. The current firmware repository and Wiki disagree in naming/mode descriptions. A generic chip datasheet is not a module connector drawing.
2. Demonstrate selected CM5/Linux full-duplex multi-codec audio and correct reference channel at 48kHz; confirm TAS5805M PBTL configuration/DSP-tool requirements. No target hardware was available to prove this in Stage 1.
3. Review and prototype the physical cutoff boundary, backfeed/transition behavior and independent indicator. The current proposal is not yet a demonstrated privacy guarantee.
4. Agree acoustic direction and reference listening product/SPL; if moving to two-way, redesign the amp/channel/load/power budget before drawing that section.
5. Check exact-SKU availability and actual component/connector drawings; final power protection, 5V tolerances, thermal performance and assembly options need detailed engineering. No final BOM/footprints are approved.
6. Qualify module connector current and assembly temperature: the Hirose socket lists 0.3A/contact (six CM4 +5V pins), whereas the budget conservatively reserves 3A for the module; this is not permission to exceed connector ratings. Its 250°C maximum reflow profile also needs reconciliation with JLC's advertised economic 255±5°C process. A qualified service/process or approved component choice is required.

If interface evidence cannot be obtained, choose a documented equivalent module or the explicitly limited whole-module-off fallback; do not build on guessed pinouts. These gaps are outcomes of the feasibility research, not silently deferred assumptions.

## What is complete and verified

Git repository and persistent [AGENTS.md](../../AGENTS.md), original brief, requirements, architecture, alternative screening, calculations/scripts/results, preliminary BOM/costs, risk/decision registers and physical validation plan are present. Manufacturer PDFs, official editable CM4IO reference CAD, processor/array models and immutable firmware README/tree snapshots are downloaded with provenance/hashes.

KiCad **10.0.8 GUI and CLI operate**. The official carrier reference exports to PDF and board-only STEP. ERC/DRC execute and correctly return nonzero for reference violations: 791 ERC findings and 712 DRC findings under inherited rules, fully retained. Those findings are not accepted Ari exceptions and not an Ari validation pass. See [toolchain report](../../reports/tooling/TOOLCHAIN.md) for warnings, inherited ignored categories and actual command logs.

## Approval requested and next authorized stage

Your brief says: **“Present significant architectural decisions and obtain my approval before committing to them.”** Please approve or amend the choices in the table, for the remaining choices, one at a time, including acoustic direction, amplifier/audio interface and power supply; microphone component, rear power-button behavior, mono output and CM5 component direction are already approved. These are consequential choices for the schematic, enclosure and cost, so they remain proposals.

After those decisions and the blocking interface/privacy evidence are resolved, Stage 2 can produce the actual pin-reviewed hierarchical KiCad schematic and review PDF. PCB routing, release exports, independent review and physical validation follow their own gates. No automated tooling result establishes production readiness or safety/regulatory compliance.

Current acoustic comparison: [compact omnidirectional screening](../architecture/OMNIDIRECTIONAL_SCREENING.md). It records geometry constraints, radial versus distributed-treble candidates, load checks and sourced driver subtotals; none is a complete prototype cost or measured performance result.

Continuation results: [CM5 reference and native power controls](../architecture/CM5_POWER_AND_CONTROL.md), [compact bass model](../calculations/COMPACT_BASS_STUDY.md), and [live sourcing ledger](../../reports/costs/live-component-prices-2026-11-25.json). These advance technical selection without establishing a complete cost or validating hardware.

While the submitted Seeed inquiry is pending, the [power support study](../calculations/POWER_COMPONENT_STUDY.md) and [expanded candidate list](../architecture/POWER_COMPONENT_CANDIDATES.csv) advance independently. They add exact inductor/capacitor/two-transistor candidates and eight passing arithmetic checks, while retaining open fast-transient, thermal, sourcing and sequencing gates. No additional creator decision or spending approval is inferred.

Further continuation: [auxiliary power/amplifier domains](../architecture/AUXILIARY_POWER_AND_AMPLIFIER.md), [expanded support candidates](../architecture/AUXILIARY_AMP_CANDIDATES.csv) and nine passing allocation/filter checks after the26November inductor update. Actual manufacturer output pairing and reference support parts are recorded; a stocked Bourns replacement resolves the observed amplifier-inductor source problem, with bias/thermal/fault/assembly checks still open. [ADR-004 power supply baseline](POWER_SUPPLY_DECISION.md) records the previous proposal; the26November compact-power review reopens it after the creator objection. Continued research does not approve this or other pending architecture choices.

The26November [LED-ring selection](../architecture/LED_RING_SELECTION.md) adds current-variant and powered-off-safe-buffer candidates, five passing timing/allocation screens, a dated live price table and documented V1.4-versus-URL revision evidence. The converter's4.7µH inductor also moves to a stocked Bourns candidate. These are reversible research selections, not creator approval or physical validation. Complete prototype cost remains pending the unresolved parts, landed sourcing and fabrication/assembly evidence.

Power recommendation reopened26November: the [compact USB-C review](../architecture/COMPACT_USB_C_POWER.md) supersedes the unchanged90W approval question. The creator objection is product steering, not approval of a replacement rating or reduced music/lighting capability.

26November USB-C detail: [input proposal](../architecture/USB_C_INPUT_PROPOSAL.md) adds controller/disconnect behavior, protection comparison and loss-aware sizing. Compact format is feasible as a direction;60/65W sufficiency and exact input circuit remain unproven.
