# Stage 1 — creator decision packet

25 November 2026. **Research/repository setup complete for review. Architecture approval pending; Stage 2 has not started.**

The concept is technically plausible with changes, but the original suggested parts do not yet form a verified music-quality, firmware-independent-privacy design. The recommendation below is deliberately conditional on explicit interface/privacy and acoustic checks. No electrical prototype has been tested, no purchases made and no manufacturing release created.

## Proposed architecture and decisions

| Decision | Recommendation | What you are choosing |
| --- | --- | --- |
| Compute platform | **CM4 wireless, 4GB RAM / 32GB eMMC**, CM4104032, starting from official CM4IO carrier | CM4 for current needs and mature reference; choose CM5 if extra local speech-processing headroom/lifecycle is more important. Exact workload/stock/price still need checking |
| Main audio path | **Mono 48kHz I2S → integrated TAS5805M PBTL**, about 25W initial electrical ceiling, subject to speaker limits | All sound sources share one final mix/EQ/volume/protection path and synchronous AEC reference. Music bypasses the microphone module's DAC/speech pipeline |
| Microphone and privacy | **ReSpeaker Flex circular, without XIAO, plus custom microphone isolation interposer** | Spend some board/connector effort to disconnect mic power and every signal physically, while keeping Flex core, playback reference and music powered. Stock circular-board mute is not sufficient evidence of the required guarantee |
| Power | **Certified 19V/90W adapter**, protected input, 8A-class 5V regulator | Conservative simultaneous-load calculation is ~69.8W at 30W audio; 65W cannot provide that case with margin |
| Acoustics | **Do not freeze the DMA105-4 as the final product driver** | Choose a simple limited-output DMA105/PR evaluation prototype, or permit higher-displacement/two-way research before freezing amp/driver topology. Matching Echo/Nest quality remains a measurement/listening goal |
| Normal power-off | **Rear momentary soft-power switch**, hardware shutdown controller, deliberate forced-hold fallback; no outage UPS | Normal shutdown protects Linux writes. Unplugging still cuts power; ordinary capacitors cannot bridge a full shutdown |
| Board arrangement | **Four-layer integrated carrier**, controls board and privacy interposer; keep bought XVF3800 processor/array module for revision A | Daughterboards are justified by acoustics/privacy/mechanics. No enclosure/PCB dimensions frozen; six layers allowed if routing/thermal review requires them |
| Budget | **Accept a higher development-prototype allowance while obtaining real quotes later** | The prior ~£250 estimate is not demonstrated for this custom design. Approval of research/design direction is separate from authorization to spend |

Record decisions against [ADR-001–008](../decisions/DECISION_REGISTER.md). Approving the architecture does not close the technical evidence gaps or authorize purchases.

## The two major findings

**Privacy:** manufacturer documents describe the original ReSpeaker's microphone-mute control as host-writable and current firmware allows button behavior changes. This does not prove that its mute circuitry is ineffective; it means the published evidence does not establish your firmware-independent guarantee. Flex separates microphones from their processor using an FPC, exposing a potentially auditable isolation boundary. The proposed switch must interrupt mic VDD, isolate all other signals to prevent backfeed, and drive a separate red indicator independently of software. Exact board documentation, circuit review and raw-channel/rail measurements are mandatory. See [audio and privacy](../architecture/AUDIO_AND_PRIVACY.md).

**Music:** a 35W driver thermal rating does not make 25W bass safe. The DMA105-4 has 2.5mm linear excursion. The preliminary model predicts >4mm with a 60Hz high-pass in the candidate boxes at 10Vrms (nominal 25W/4Ω). A PR improves tuning but does not remove this excursion limit. Keep bass output limited or choose a more capable acoustic system. No calculated curve establishes Echo/Nest equivalence. See [calculations](../calculations/POWER_AUDIO_ACOUSTICS.md).

## Estimated costs

GBP per usable unit, gross planning allowances; **no verified quotations**. Includes PCB fabrication/assembly/components, CM4, Flex, evaluation driver + one PR, enclosure, adapter, antenna/thermal/harness allowance and allocated shipping. Labour/review/instruments, certification, revisions and a potential two-way redesign are excluded.

| Quantity | Unit estimate | Unit budget with 25% reserve |
| ---: | ---: | ---: |
| 1 | **£647** | **£809** |
| 5 | **£447** | **£559** |
| 10 | **£399** | **£499** |
| 100 | **£314** | **£393** |

One usable prototype absorbs small-batch PCB/assembly/setup minimums. Prices/discounts are assumptions and uncertainty is at least ±35%; the reserve is not a guaranteed ceiling. [Full category breakdown and exclusions](../calculations/COST_ESTIMATE.md); [32-row architectural BOM](../architecture/PRELIMINARY_BOM.csv). No cost saving below £250 is claimed.

## Technical blockers before detailed circuit commitment

1. Confirm exact Flex hardware revision, FPC mapping/orientation, all microphone power paths, MEMS parts, 48kHz slave clocks and **MCLK arrangement**. The current firmware repository and Wiki disagree in naming/mode descriptions. A generic chip datasheet is not a module connector drawing.
2. Demonstrate CM4/Linux full-duplex multi-codec audio and correct reference channel at 48kHz; confirm TAS5805M PBTL configuration/DSP-tool requirements. No target hardware was available to prove this in Stage 1.
3. Review and prototype the physical cutoff boundary, backfeed/transition behavior and independent indicator. The current proposal is not yet a demonstrated privacy guarantee.
4. Agree acoustic direction and reference listening product/SPL; if moving to two-way, redesign the amp/channel/load/power budget before drawing that section.
5. Check exact-SKU availability and actual component/connector drawings; final power protection, 5V tolerances, thermal performance and assembly options need detailed engineering. No final BOM/footprints are approved.
6. Qualify module connector current and assembly temperature: the Hirose socket lists 0.3A/contact (six CM4 +5V pins), whereas the budget conservatively reserves 3A for the module; this is not permission to exceed connector ratings. Its 250°C maximum reflow profile also needs reconciliation with JLC's advertised economic 255±5°C process. A qualified service/process or approved component choice is required.

If interface evidence cannot be obtained, choose a documented equivalent module or the explicitly limited whole-module-off fallback; do not build on guessed pinouts. These gaps are outcomes of the feasibility research, not silently deferred assumptions.

## What is complete and verified

Git repository and persistent [AGENTS.md](../../AGENTS.md), original brief, requirements, architecture, alternative screening, calculations/scripts/results, preliminary BOM/costs, risk/decision registers and physical validation plan are present. Manufacturer PDFs, official editable CM4IO reference CAD, processor/array models and immutable firmware README/tree snapshots are downloaded with provenance/hashes.

KiCad **10.0.8 GUI and CLI operate**. The official carrier reference exports to PDF and board-only STEP. ERC/DRC execute and correctly return nonzero for reference violations: 791 ERC findings and 712 DRC findings under inherited rules, fully retained. Those findings are not accepted Ari exceptions and not an Ari validation pass. See [toolchain report](../../reports/tooling/TOOLCHAIN.md) for warnings, inherited ignored categories and actual command logs.

## Approval requested and next authorized stage

Your brief says: **“Present significant architectural decisions and obtain my approval before committing to them.”** Please approve or amend the choices in the table, particularly microphone/privacy, acoustic direction, 90W supply, soft-power behavior and budget. These are consequential choices for the schematic, enclosure and cost, so they remain proposals.

After those decisions and the blocking interface/privacy evidence are resolved, Stage 2 can produce the actual pin-reviewed hierarchical KiCad schematic and review PDF. PCB routing, release exports, independent review and physical validation follow their own gates. No automated tooling result establishes production readiness or safety/regulatory compliance.
