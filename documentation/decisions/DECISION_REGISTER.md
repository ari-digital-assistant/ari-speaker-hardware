# Architecture decision register

Date: 25 November 2026. **ReSpeaker Flex component choice, rear power-button behavior, mono output and CM5 component choice approved on 25 November 2026; other major choices remain pending.** Research commits preserve proposals; they do not approve component purchase or schematic commitment.

| ID | Proposed decision | Reason / alternatives | Status |
| --- | --- | --- | --- |
| ADR-001 | CM5104032 CM5 wireless / 4GB / 32GB | Extra compute headroom; advertised matching-module premium about £9 including VAT; carrier/power/thermal review required | Component direction approved 2026-11-25; workload, sourcing, pinout and power/cooling verification pending |
| ADR-002 | Mono 48kHz I2S music, TAS5805M in PBTL, final render data also feeds AEC | Music bypasses speech DAC/pipeline; shared clock/reference; analogue DAC+amp or USB reference duplication add other risks | Mono output approved 2026-11-25; amplifier, driver arrangement and detailed signal path remain proposed; MCLK/Linux/firmware gates open |
| ADR-003 | ReSpeaker Flex circular 100005504 without XIAO, custom FPC privacy interposer | Accessible mic-only boundary; separate supply/signal cutoff preserves core/reference/music; whole-module shutdown fallback loses active AEC path | Component choice approved 2026-11-25; exact connector/clock/privacy evidence still required; cutoff circuit not yet approved or validated |
| ADR-004 | 19V/90W certified external supply, protected input and 8A-class 5V buck | Conservative maximum 69.8W at 30W audio, 83.8W with 20% margin; 65W needs enforced limitations | Proposed — creator approval and electrical/thermal sourcing checks pending |
| ADR-005 | Compact two-way direction: more capable bass/midrange driver plus tweeter | Original driver requires bass limiting; exact drivers, amplifier/crossover, enclosure and price remain to evaluate | Conditionally approved 2026-11-25: must remain a sensible compact home speaker, not monitor-speaker sized; cost check still required; exact parts and fit remain unverified; preferred maximum 200H × 150W × 150D mm accepted below |
| ADR-006 | Rear momentary power button: normal press turns on or requests a clean shutdown; long hold forces off if hung | Allows Linux to finish writing before normal power-off | User-visible behavior approved 2026-11-25; controller, circuit and hold duration remain to design/verify. No purchase or outage-backup decision included |
| ADR-007 | Four-layer carrier starting point; separate controls and privacy interposer as justified; footprint/cost/stack-up reviewed before layout | Compact, serviceable and acoustically separable; move to six layers if return paths/thermal needs demand | Proposed — creator approval before detailed design |
| ADR-008 | Establish a sourced cost estimate; previous allowance model withdrawn | Previous totals lacked a defensible pricing basis. Neither £250 nor the withdrawn total is demonstrated. | Open — no budget increase or spending authorized |
| ADR-009 | No battery backup in revision A | Keep the first version mains-powered; normal button shutdown remains required | Approved 2026-11-25: creator replied “No” when asked whether the first version needs battery backup. No outage shutdown hold-up capability established |
| ADR-010 | Gradually reduce deep bass near maximum volume, retaining fuller bass at normal listening levels | Compact enclosure and driver excursion trade-off; limits require measurements and tuning | Behavior approved 2026-11-25 with “Yes”; no exact DSP curve, threshold, parts or achieved bass/loudness performance approved |
| ADR-011 | Discreet rear/underside electronics vents; separate sealed acoustic chamber; aim for fanless cooling | Compact home-speaker appearance with an explicit thermal path | Vent placement direction approved 2026-11-25 with “yes”; dimensions, heatsink and fanless thermal performance remain unvalidated |
| ADR-012 | Omit external USB accessory host port; retain internally accessible programming/recovery connection | No everyday USB accessory use identified | Approved 2026-11-25 with “yes”; supersedes original external-host requirement; connector and CM5 recovery circuit remain to verify |
| ADR-013 | Wi-Fi-only networking; omit Ethernet socket/magnetics | Creator prefers wireless networking; Bluetooth remains required | Approved 2026-11-25 with “wifi only”; supersedes original practical-Gigabit-Ethernet preference. Module PHY remains intrinsic; unused interface handling requires manufacturer review |
| ADR-014 | Automatically start when power returns after an outage | Restore normal operation without requiring a button press | Behavior approved 2026-11-25 with “yes”; power-controller logic, reset states and repeated-outage tests remain to design/verify; no battery backup |
| ADR-015 | Preferred overall maximum 200mm high × 150mm wide × 150mm deep; aim smaller | Creator wants a compact home speaker and says “Try not to exceed those dimensions” | Accepted 2026-11-25 as a preferred size ceiling; actual shape, placement, PCB outline, fit, cooling and acoustic performance remain to verify. Discuss any required exceedance before changing the target |

## Recorded creator instruction — 25 November 2026

The creator approved the proposed change from the original circular ReSpeaker XVF3800 to ReSpeaker Flex Circular-4, without XIAO, with: “Fair enough, change approved. next?” This accepts the component direction subject to the previously explained verification. It does not approve purchases, the detailed privacy circuit, other architectural choices or starting Stage 2.

The creator then replied “ok” to the explained rear power-button behavior: press once to turn on or shut down properly, hold for several seconds to force off if stuck. This approves the behavior in ADR-006, not a particular controller, detailed circuit, exact timing or outage backup.

The creator replied “yes” to mono output from a single Ari Speaker. This accepts mixing left and right channels into one output, not the proposed amplifier, driver count/topology, exact interface or a performance claim.

The creator requests plain explanations and **one decision at a time**. The creator replied “ok” to switching to CM5 wireless with 4GB RAM and 32GB eMMC after the like-for-like advertised price comparison. This approves ADR-001 component direction, not purchases, a universal CM4/CM5 carrier, a cooling solution, supply sizing or starting Stage 2. See the [architecture comparison](../architecture/SYSTEM_ARCHITECTURE.md).

The creator conditionally accepted the two-driver direction: “Ok, as long as its size still makes snese for a home speaker... I mean I don't want this thing to be the size of a monitor speaker”. ADR-005 therefore permits a compact home-speaker two-way proposal subject to size and cost checks. The later preferred maximum is recorded below; no exact driver pair, price increase, amplifier/crossover topology or performance claim is approved. Present an overall envelope and sourced cost before settling exact parts; do not assume the earlier 2–4L net acoustic studies meet this constraint.

## Stage gates

- **Stage 1 → Stage 2:** record explicit creator decisions above; close exact microphone interface/MCLK and privacy-boundary evidence gaps, or record an agreed alternative. Check exact BOM availability and acoustic topology. Research/review may continue without implying approval to commit an unresolved interface.
- **Stage 2 → Stage 3:** pin-verified hierarchical schematic, calculations, documented ERC results and reviewed schematic PDF; creator/reviewer acceptance before routing per brief.
- **Stage 3 → Stage 4:** visually reviewed layout/layers, current stack-up/impedance rules, DRC results with each exception justified, complete 3D/mechanical checks.
- **Stage 4 → manufacture:** independent engineer review package and release approval; verified BOM/CPL/rotation and source stock; explicit separate approval to place orders/incur costs. Never treat an export as approval.
- **Physical prototype acceptance:** measured electrical, privacy, thermal, acoustic and reliability evidence; failures feed a new revision. No automated check establishes production readiness or regulatory compliance.

Future approvals should name the ADR, choice, date and creator instruction. Preserve disagreements and technical blockers; do not mark an ADR accepted merely because a commit exists.
