# Architecture decision register

Date: 25 November 2026. **No creator approvals have been recorded.** Research commits preserve proposals; they do not approve component purchase or schematic commitment.

| ID | Proposed decision | Reason / alternatives | Status |
| --- | --- | --- | --- |
| ADR-001 | CM4104032 CM4 wireless / 4GB / 32GB | Mature official carrier reference, current interface needs; CM5 for extra local STT headroom/lifecycle, with carrier review | Proposed — creator approval and workload/sourcing checks pending |
| ADR-002 | Mono 48kHz I2S music, TAS5805M in PBTL, final render data also feeds AEC | Music bypasses speech DAC/pipeline; shared clock/reference; analogue DAC+amp or USB reference duplication add other risks | Proposed — creator approval; MCLK/Linux/firmware gates open |
| ADR-003 | ReSpeaker Flex circular 100005504 without XIAO, custom FPC privacy interposer | Accessible mic-only boundary; separate supply/signal cutoff preserves core/reference/music; whole-module shutdown fallback loses active AEC path | Proposed — creator approval; exact connector/clock/privacy evidence required |
| ADR-004 | 19V/90W certified external supply, protected input and 8A-class 5V buck | Conservative maximum 69.8W at 30W audio, 83.8W with 20% margin; 65W needs enforced limitations | Proposed — creator approval and electrical/thermal sourcing checks pending |
| ADR-005 | Do not freeze DMA105-4 for final acoustics; evaluate 2–4L net PR options and higher-displacement/two-way alternatives | Nominal 25W bass excursion exceeds Xmax even with HPF; quality cannot be inferred from 35W rating | Proposed — creator to choose simple evaluation baseline versus acoustic redesign direction |
| ADR-006 | Rear momentary soft-power switch with hardware controller and forced-hold fallback; no outage UPS in revision A | Graceful normal shutdown without multi-farad storage; maintained hard-cut switch is simpler but interrupts Linux writes | Proposed — creator approval of user-visible behavior pending |
| ADR-007 | Four-layer carrier starting point; separate controls and privacy interposer as justified; footprint/cost/stack-up reviewed before layout | Compact, serviceable and acoustically separable; move to six layers if return paths/thermal needs demand | Proposed — creator approval before detailed design |
| ADR-008 | Rebudget custom prototype above £250; request real quote only after reviewed CAD | Estimates ~£647/£447/£399/£314 at 1/5/10/100 before contingency; no verified quotations | Proposed — creator budget direction pending; no spend authorized |

## Stage gates

- **Stage 1 → Stage 2:** record explicit creator decisions above; close exact microphone interface/MCLK and privacy-boundary evidence gaps, or record an agreed alternative. Check exact BOM availability and acoustic topology. Research/review may continue without implying approval to commit an unresolved interface.
- **Stage 2 → Stage 3:** pin-verified hierarchical schematic, calculations, documented ERC results and reviewed schematic PDF; creator/reviewer acceptance before routing per brief.
- **Stage 3 → Stage 4:** visually reviewed layout/layers, current stack-up/impedance rules, DRC results with each exception justified, complete 3D/mechanical checks.
- **Stage 4 → manufacture:** independent engineer review package and release approval; verified BOM/CPL/rotation and source stock; explicit separate approval to place orders/incur costs. Never treat an export as approval.
- **Physical prototype acceptance:** measured electrical, privacy, thermal, acoustic and reliability evidence; failures feed a new revision. No automated check establishes production readiness or regulatory compliance.

Future approvals should name the ADR, choice, date and creator instruction. Preserve disagreements and technical blockers; do not mark an ADR accepted merely because a commit exists.
