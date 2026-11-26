# Mechanical planning and manufacturer CAD

**Creator constraint, 25 November 2026:** the two-way direction is conditionally approved only while the product remains a sensible compact home speaker; monitor-speaker size is not acceptable. Preferred overall maximum accepted 25 November 2026: 200mm high × 150mm wide × 150mm deep; aim smaller. The creator said “Try not to exceed those dimensions”. Discuss any necessary exceedance before changing this target; it is not a validated fit or frozen enclosure geometry. Show a proposed overall envelope and sourced cost before settling exact drivers. Earlier 2–4L net acoustic studies are not accepted product dimensions.

No Ari PCB outline or enclosure dimensions are frozen. Printed volume must follow acoustic selection, component placement, electrical clearances and thermal/RF work.

Available original manufacturer geometry in `references/reference-designs/`:

- `cm4-step.zip`: official Compute Module models; source and SHA-256 recorded in the reference inventory.
- `cm4io-upstream/`: official carrier PCB and included component models; reference geometry only, some upstream models are approximate or separately licensed per its README.
- `flex-core.step`, `flex-circular.step`, `flex-core.dxf`, `flex-circular.dxf`: Seeed Flex core and circular array reference models/drawings from the Wiki Resources links.
- `respeaker-original.step` and `../datasheets/respeaker-original-mechanical.pdf`: comparison geometry for the original circular board. Its STEP filename includes XIAO; do not assume every model represents the no-XIAO assembly.

These are downloaded references, **not Ari mechanical exports**. Verify units, file revision and match to physical samples before enclosure release. STEP bounding geometry does not establish connector tolerances, screw lengths or mic inlet orientation. Confirm third-party model terms before redistribution/product integration.

Use a sealed acoustic chamber and a separate vented electronics chamber. Discreet rear/underside ventilation was creator-approved on 25 November 2026, aiming for fanless cooling. Vent area, airflow clearances and heatsink details require thermal design and physical testing; approval is not evidence that CM5 can run fanless in the final enclosure. The 2/3/4L calculations are **net air volumes**; add actual driver/PR intrusion, damping, braces and seals. Two/three-dimensional driver drawings come from exact manufacturer sheets, not the nominal "4-inch" description. Leave at least the manufacturer's full radiator/driver travel plus a documented assembly tolerance; grille/fabric, nuts and cables cannot enter that volume. PETG shell stiffness, braces, gasket compression and screw inserts need acoustic and heat/creep assessment.

Keep microphones clear of the dial/ring and source vibration; orient their acoustic ports correctly, use compliant mounting without blocking inlets, and retain access to the FPC/privacy interposer. Routing a long PDM cable near Class-D wires is a signal-integrity/EMI problem; use the shortest practical supported cable and inspect its return path.

Place DC power on an accessible rear face. Ethernet was omitted by creator decision on 25 November 2026; Wi-Fi-only networking and Bluetooth remain. The external USB accessory port was removed by creator decision on 25 November 2026; programming/recovery and UART remain accessible inside the enclosure. Provide strain relief, controlled wire loops and removable/labelled connectors. Separate speaker current wiring from microphone/control cables. Put heat-spreading metal in the electronics chamber, outside antenna clearance volumes. The official external antenna may ease this conflict; internal-antenna cutouts are still mandatory if selectable.

The creator's A1 Mini is the intended printer. Check its actual configured build volume and assembly strategy when designing the enclosure rather than treating a single-piece print as a fixed requirement. Split panels/chambers are acceptable only with deliberate airtight joints and serviceability. No new printer tooling/dependencies were installed.

Creator preference recorded 25 November 2026: broad sound coverage around the speaker. Screen radial/waveguide or distributed-treble arrangements before settling driver orientation; maintain microphone vibration isolation, sealed acoustic volume, vents and RF clearances. No omnidirectional performance is demonstrated.

26November cost/thermal follow-through: Raspberry Pi SC1752 passive cooler is a working56×41×12.7mm reference-envelope candidate at retailer£4.80incVAT. Manufacturer RP-008184-DS-1/December2024 was web-reviewed; original download403 means no local hash is claimed. It needs mounting/RF/electrical clearances and actual closed-case tests. PETGMatte is only a material-price/density comparator after the oldHF URL redirected; it is not a qualified substitute material. [Cost coverage](../documentation/calculations/STAGE1_COST_COVERAGE.md) separates consumed material from whole-spool cash cost.
