# Ari Speaker engineering instructions

## Scope and authority

- Read `documentation/requirements/ORIGINAL_BRIEF.md` and the current `README.md` before engineering work.
- Creator clarification,27November2026: Ari Speaker is a personal prototype for the creator, not a product for sale. The Ari schematics are intended to be open source so others may build their own. This clarification governs interpretation of the original brief. Optimize for one working, affordable, buildable unit.
- Use practical prototype engineering: verify actual pin connections, power limits, audio compatibility and physical microphone cutoff, and retain the requested independent electronics review. Commercial certification, production qualification, exhaustive lifecycle studies and additional fault-redundancy requirements are not project deliverables unless specifically requested.
- Current authorized scope: Stage 1 is complete and creator-accepted. On 26 November 2026 the creator authorized Stage 2 schematic design with “Do it. In the mean time, if they reply, I'll paste any reply I get”. Continue editable schematics, calculations, reference checks and review artifacts within the accepted framework. Material architectural changes still require a concrete creator decision; PCB routing and manufacturing release are not authorized by this instruction.
- Preserve the distinction between a proposal, a documented manufacturer fact, a calculated estimate, an observed tool result, and physical validation. Record the evidence and date.
- This is an engineering prototype pending independent professional electronics review and physical testing. ERC/DRC success is not electrical, acoustic, safety or regulatory validation.

## Work and permissions

- Use Git and commit coherent engineering milestones. Do not push, order hardware, incur costs, or install dependencies without explicit authorization.
- Keep changes within this repository. Do not alter global KiCad libraries, operating-system security settings, or other projects.
- Explain choices in plain language and discuss **one creator decision at a time**. Do not bundle approval questions or ask the creator to resolve routine engineering details. Continue authorized work without waiting for acknowledgements of progress updates. Pause only for a concrete unresolved creator choice, required permission, or information that blocks further useful work. The creator explicitly objects to having to repeatedly prompt continuation.
- Make reversible research and documentation decisions autonomously. Present major architectural choices as proposals until approved; never record silence as approval.
- Do not integrate a bare XMOS processor without confirmed firmware, licensing, reference designs and practical integration evidence.
- Retain every genuine ERC/DRC result; fix violations or document each precise engineering justification. Never suppress legitimate warnings to obtain a clean report.
- Keep the working schematic, BOM and a short list of concrete remaining tasks current. Add a calculation/report/check only when it resolves a specific component, connection, value, fit, cost or prototype test decision. Avoid repeated review packets, status rewrites and checks with no design consequence.
- Resolve routine choices autonomously using documented reference circuits and reasonable margins. Record bounded assumptions for bring-up where appropriate; reserve a design hold for a concrete unresolved connection, damaging operating condition, essential function or genuinely missing creator choice. An unresolved detail in one section is not a reason to stop independent work.
- Prioritize the cost and assembly of one prototype. Previously requested5/10/100 comparisons are secondary estimates and must not turn into a production-readiness programme.

## Evidence and design

- Use primary manufacturer datasheets and reference designs for pins, specifications, footprints, mechanical dimensions and electrical requirements. Record exact document revisions, downloaded-file hashes and upstream URLs.
- Start the carrier from the official Raspberry Pi Compute Module IO reference design; preserve the downloaded original and its notices. Do not pass reference files off as an Ari design.
- Never invent MPNs, stock, prices, assembly eligibility, pin assignments, measurements or test outcomes. Use `TBD` when not verified. Supplier listings and quotations expire.
- Maintain reproducible calculations with units, assumptions, margins and limits. Keep arithmetic checks distinct from circuit simulation and hardware measurements.
- All audible sources must share the playback/AEC reference path. Do not assume two unrelated USB audio clocks remain synchronized, or a speech pipeline has music bandwidth.
- Physical microphone privacy must be independent of Linux, application software and microphone firmware. Check alternate power, signal backfeed and every capture path. A software/GPIO mute request alone is insufficient.
- BTL/PBTL speaker outputs float: neither speaker terminal connects to ground. Verify the exact device's prescribed parallel topology and output filter before routing.
- Keep RF clearances, acoustic isolation, regulator/Class-D loops, power sequencing and thermal constraints explicit. Do not fix board/enclosure dimensions before placement and acoustic work.

## Deliverables

- Keep requirements, architecture, BOM, risks, decision status and test plans consistent. Link evidence near important claims.
- Every candidate BOM item needs selection status, exact MPN where verified, manufacturer, source, package, estimated cost and sourcing/alternative notes. An architectural BOM is not an assembly BOM.
- Stage-specific artifacts belong in their documented directories. Never place unapproved or diagnostic exports in a release/manufacturing package.
- Verify installed tool versions and supported commands before using automation. Do not claim a command ran unless its log exists.
