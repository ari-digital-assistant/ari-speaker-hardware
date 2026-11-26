# Stage 1 — consolidated decision packet

26 November 2026. **Stage 1 complete and creator-accepted26November2026 with primary/fallback alternatives; Stage 2 schematic design is now explicitly authorized and in progress; see the [draft review](../stage2/SCHEMATIC_REVIEW.md).** Read the [closeout review](STAGE1_CLOSEOUT.md) for the deliverable audit, consolidated proposal, cost evidence and the exact remaining gates. The earlier incremental packet is preserved in Git history; its outdated CM4/Hirose and large-brick assumptions are not the current recommendation.

| Area | Current position |
| --- | --- |
| Compute | Approved CM5104032 wireless4GB/32GB; official CM5IOrev2 is the carrier starting point; exact Amphenol sockets remain conditionally qualified |
| Voice/privacy | Approved Flex Circular-4 withoutXIAO; microphone-only power/signal isolation proposed; exact board/clock evidence pending Seeed |
| Music | Mono approved. Proposed common48kHz playback/AEC path, TAS5805MPWPR PBTL, ND105-4 plus ND20FA-6 and DMA105-PR; passive crossover and radial guides require design/validation |
| Power | Compact USB-C wall-plug direction;65W A2663 and matched cable are cost/qualification candidates only. STUSB4500QTR/TPS259470ARPWR proposal; no rating or reduced performance approved |
| Size/coverage | Preferred maximum200H×150W×150Dmm, aim smaller; broad horizontal coverage;1.2–1.6L net acoustic study, actual fit unproven |
| Boards | Four-layer carrier plus controls/ring board and privacy interposer proposed; no Ari circuit/layout exists |
| Cost | [Sourced coverage](../calculations/STAGE1_COST_COVERAGE.md): one-prototype priced subset£330.94 before assembly and missing required items; **complete total remainsTBD**. Fee sensitivities are not all-in prices |

The [Stage 2 handoff](STAGE2_HANDOFF.md) carries exact interface/privacy checks, branch selection and complete costing forward. These no longer prevent the accepted research stage from closing. The [decision register](../decisions/DECISION_REGISTER.md) retains every actual approval. The subsequent creator statement accepting the answered questions with alternatives closes Stage1; it does not establish tested performance, a final rating/price or purchase approval.

The original brief requires approval before commitment to significant architecture. No repeated Stage1 approval is requested. Complete cost remains owed; the partial subtotal is not presented as the finished price. Do not ask the creator to choose routine resistors, packages or protection-chip details.

Research [calculations](../calculations/POWER_AUDIO_ACOUSTICS.md), [architecture](../architecture/SYSTEM_ARCHITECTURE.md), [audio/privacy](../architecture/AUDIO_AND_PRIVACY.md), [BOM](../architecture/PRELIMINARY_BOM.csv), [risk register](RISK_REGISTER.md), [validation plan](../testing/VALIDATION_PLAN.md) and genuine [tool diagnostics](../../reports/tooling/TOOLCHAIN.md) remain linked engineering evidence. No physical validation or complete assembly quotation exists.
