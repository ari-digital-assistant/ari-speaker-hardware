# Stage 1 closeout review

26 November 2026. **Research deliverables assembled; Stage 1 acceptance and Stage 2 entry are NOT complete.** The creator requested completion of Stage 1. This report replaces repeated incremental milestone summaries with one bounded review of what exists, what is recommended and what genuinely remains unresolved. It does not label unresolved requirements as passed.

## Product proposal to carry forward

Use the approved CM5 wireless4GB/32GB and Flex Circular-4 without XIAO. Propose one TAS5805M mono-PBTL amplifier, ND105-4 bass/midrange driver, ND20FA-6 tweeter and one DMA105-PR. A passive two-way crossover and radial acoustic guides are part of the proposed system; their values, impedance, response and placement are not settled by selecting those three transducers. All playback sources pass through a common48kHz host render/protection path before the amplifier/AEC-reference fork. Use shared clocking, not unrelated USB audio clocks.

Aim within the accepted200mm high×150mm wide×150mm deep maximum, preferably smaller, with1.2–1.6L net acoustic volume as the study range. Use a sealed acoustic chamber, isolated microphone mounting and a separate discreetly vented electronics space. A four-layer carrier plus controls/lighting board and privacy interposer is the working board arrangement; six layers remain a possible engineering response if routing requires it. These are architectural proposals, not fixed outlines or proof of acoustic/thermal fit.

Carry forward the compact USB-C wall-plug direction. Anker A2663/65W plus A8757/100W-labelled cable are **costed qualification candidates**, not an approved or proven power solution. STUSB4500QTR negotiation and TPS259470ARPWR protection are working chip proposals. A full20V contract must precede main-load enable; disconnect-safe gating, current/inrush limits and coordinated surge protection must be designed explicitly.60/65W adequacy at all simultaneous loads remains open. The withdrawn90W desktop brick and industrial reverse-FET set are excluded from this proposal's price coverage.

The CM5 passive cooler SC1752 is a working mechanical/thermal candidate. Its manufacturer brief was web-reviewed; the direct original-file download returned403 and no local hash is claimed. Its existence does not prove enclosed fanless performance. The CM5 onboard antenna is a placement option; the£4.80 official external kit is a nonadditive alternative whose108mm rod would need deliberate product integration. Do not silently add an external aerial outside the preferred envelope.

Keep approved behavior: rear brief-press on/clean shutdown and long-hold force-off, automatic outage restoration, Wi-Fi/Bluetooth, no battery, no external USB accessory host, broad horizontal listening coverage and bass reduction near maximum volume. Physical microphone power/signal cutoff and its separate red indicator must remain independent of host and microphone firmware. No simpler software-mute substitution is accepted.

## Original Stage 1 deliverable audit

The [original brief](../requirements/ORIGINAL_BRIEF.md), section14, requests research deliverables including identification of unresolved requirements. An unresolved physical test is not itself a missing research document; it must remain a clearly assigned later gate. This distinction does not turn missing interface documentation or a missing cost into a pass.

| Original deliverable | Current evidence | Result |
| --- | --- | --- |
| Inspect KiCad/tools | [Recorded toolchain](../../reports/tooling/TOOLCHAIN.md), version10.0.8 and retained CLI logs | Done |
| Establish Git repository | Local main, coherent commits; no remote push | Done |
| Persistent engineering instructions | [AGENTS.md](../../AGENTS.md) | Done |
| Record requirements | [Requirement register](../requirements/REQUIREMENTS.md) and approved amendments | Done |
| Identify unresolved requirements | Decision/risk registers and explicit gates below | Done |
| Research primary datasheets/reference designs | [Source manifest](../../references/sources.json), retained originals and documented retrieval gaps | Done with named source gaps |
| Download relevant materials | Official CM4IO/CM5IO originals, manufacturer PDFs/models, integrity inventory | Done with named source gaps |
| Evaluate alternatives | CM4/CM5, microphone/cutoff approaches, digital/analogue audio, acoustic and compact-power studies | Done |
| Develop system architecture | [Architecture](../architecture/SYSTEM_ARCHITECTURE.md), audio/privacy and USB-C proposals | Conditional proposal complete; interface commitment blocked |
| Preliminary BOM | [Architectural BOM](../architecture/PRELIMINARY_BOM.csv), expanded candidate tables; unknowns explicitlyTBD | Present; not an assembly/purchase BOM |
| Engineering risks/questions | [Risk register](RISK_REGISTER.md), [validation plan](../testing/VALIDATION_PLAN.md), gates below | Done |

The original additional costing requirement and the creator's parts-first/full-cost instruction are **not satisfied by a partial subtotal**. Creator approval of remaining significant architecture is also outstanding. Therefore this audit does not mark the whole stage accepted or authorize Stage 2.

## What the cost evidence actually says

[Detailed cost coverage](../calculations/STAGE1_COST_COVERAGE.md) and its reproducible script cover1/5/10/100units. For one prototype, the currently priced subset is **£330.94**, including the Compute Module, Flex, three acoustic parts, candidate charger/cable/cooler,18priced electronic lines/minimum buys and bare-board fabrication proxies. This uses retained23November ECB reference conversion and an explicit20%VAT model; it is **not a checkout quotation or a complete prototype cost**.

Adding the published-fee scenarios gives£418.57 for the economic assumption or£529.85 for the standard assumption, **both still incomplete**. Neither economic eligibility nor either assembly bill has been established for Ari. These are not a£419–£530 all-in range. This explains a real reason one-off custom electronics can cost more than the£250 reference without reviving the withdrawn£647 allowance model: multiple designs incur setup/feeder/fixture charges, and the first prototype purchases spare boards and minimum component quantities.

Explicitly unpriced are the remaining input protection/gating, precision and bulk passives, actual FPC/harness/service connectors, physical privacy switch/indicator/buttons, passive crossover, acoustic finishing, printed assembly and freight/import/payment costs. Actual fabrication/assembly quote needs schematic-derived BOM/CPL and board data. No reference CAD was uploaded in place of an Ari design. The100unit sourcing scenario also exceeds observed buck/supervisor stock; CM5 and woofer backorder observations prevent calling the basket immediately buildable. No artificial volume discount is applied to modules or drivers.

## Remaining gates and concrete actions

| Gate | Close condition | Current state / action |
| --- | --- | --- |
| G1: Flex interface evidence | Exact hardware revision, connector orientation/mapping, all mic power/backfeed routes, clock directions/MCLK requirements and supported48kHz firmware configuration | **Open external evidence gate.** Public Wiki gives a connector table but not sufficient revision-specific electrical documentation. Current official firmware README re-read26November matches the retained blob `74aeceac961c324a31af2a06cc5503e15b115b67`; it supplies no new clock schematic. [Authorized inquiry](../sourcing/SEEED_FLEX_TECHNICAL_INQUIRY.md) was submitted25November; no reply is evidenced. Do not invent pin wiring or switch to another module/fallback silently |
| G2: complete cost | Resolve remaining BOM bundles with source/quantity/price or a defensible explicitly estimated basis; quote actual assembly when data exists | **Open.** Priced coverage and fee formulas are now provided. Missing prices are not zero; no arbitrary contingency or unsupported all-in range |
| G3: architecture acceptance | Creator accepts remaining significant power/audio/board choices, one at a time, after a concrete recommendation/cost review | **Open.** Existing approvals are retained; “Finish stage1” is not blanket approval of unresolved changes or spending |
| G4: schematic readiness | G1 resolved or an explicitly agreed documented alternative; coherent power/crossover/clock topology and exact interface sources | **Not ready.** Detailed Ari schematic remains absent, as required by current authority |

Circuit implementation tasks—exact pull-ups/precision values, eFuse timing/TVS/SOA, verified pin assignments, complete carrier decoupling and crossover impedance—belong to the authorized schematic stage after architectural evidence/decisions. Actual board placement/routing and mechanical exports belong to Stage3. Privacy, AEC, acoustic quality, thermal behavior and reliability require physical validation; their documented plans are not test results. Bench work also needs separate equipment/hardware procurement approval; none has been ordered.

## Validation and release status

Research calculations are arithmetic/linear screens. Package integrity, local links, BOM fields, original-reference hashes and preservation of genuine ERC/DRC findings are checked by `scripts/check_stage1.py`. An additional closeout check records the unmet G1–G4 gates separately from document-integrity success. Reference ERC791findings and DRC712findings remain retained; there is no Ari ERC/DRC result, schematic, PCB, assembly quotation, manufacturing release or physical validation.

No dependencies installed, no supplier follow-up sent, no paid work commissioned, no order/cart saved, no manufacturer upload and no remote push occurred during this closeout work. The only earlier supplier communication remains the specifically authorized Seeed inquiry.
