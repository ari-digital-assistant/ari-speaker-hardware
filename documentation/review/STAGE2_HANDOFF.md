# Stage 2 handoff from accepted research

26 November 2026. **Stage 1 complete and creator-accepted with alternatives. Stage 2 — schematic design was explicitly authorized on 26 November 2026 and is in progress; see the [current draft review](../stage2/SCHEMATIC_REVIEW.md).** This handoff records the accepted research framework and the checks required when implementing it. It does not claim physical validation or a complete prototype price.

## Audio routes

**Primary proposal:** CM5 final mono48kHz render → one synchronous digital path shared by the external digital amplifier and Flex AEC reference; Flex processed capture returns to CM5. TAS5805MPWPR in monoPBTL remains the working amplifier candidate. Confirm actual module pad directions, clocks/MCLK, firmware, format/channel routing and Linux multi-codec support before committing the corresponding schematic wiring. Keep every audible source, volume-dependent protection and final volume represented in the reference.

**Fallback approach accepted for investigation:** CM5USB → Flex playback/DAC/headphone output → suitable analogue-input20–30W-class power amplifier → loudspeaker/crossover. This uses the Flex playback path instead of a second independent USB sound card. The proposed TAS5805M has digital input and is not an amplifier for the headphone signal. Select an analogue-input part and match coupling, input range, gain, noise and startup/shutdown behavior before drawing that branch. Do not directly tie stereo headphone outputs together to obtain mono; confirm routing or use a designed summing network. Do not feed floating Class-D speaker terminals into an ordinary grounded amplifier input.

Manufacturer evidence: [Seeed Flex guide](https://wiki.seeedstudio.com/respeaker_flex_introduction/) describes its TLV320AIC3104 DAC/headphone output and built-in TPA3139D2 speaker amplifier, advertising10W/4Ω operation with12V supply. The [TI TPA3139D2 datasheet](https://www.ti.com/lit/ds/symlink/tpa3139d2.pdf), SLOS810A/August2020, identifies the device as a Class-D amplifier; its chip ratings are not a measured board rating. These sources were web-reviewed during the discussion; no newly downloaded PDF/hash is claimed here.

Qualify fallback playback bandwidth/frequency response, noise/distortion, usable output level, clipping and the complete AEC reference behavior with the chosen firmware. A48kHz interface label does not establish full-band music playback. Fixed downstream gain/processing must be accounted for; avoid untracked dynamic processing after the reference. Playback, capture and recovery must work in both microphone-live and physical-cutoff states. These are checks, not observed results.

The built-in10W amplifier is an additional evaluation possibility. It is below the original20–30W output target; selecting it as the only final amplifier would require discussion of any resulting performance compromise. Stage1 acceptance does not make that choice or establish Echo/Nest-equivalent sound.

## Microphone cutoff

Use an interposer between Flex core and the separate microphone ribbon/array. A maintained physical control interrupts microphone supply and isolates all relevant non-ground clock/data/GPIO conductors; keep grounds appropriately connected. Isolation and the separate red indicator cannot be overridden by Linux or microphone firmware. Verify physical contact numbering/orientation, both power contacts, actual populated/unused signals, alternate backfeed routes, rail discharge, power-up and reconnect sequencing. The public FPC table supplies a starting point, not an unchecked footprint.

Obtain manufacturer confirmation where available or verify the actual revision with proper electrical inspection and independent review. The pending support request remains useful; waiting for it is no longer a research-stage completion gate. Do not claim privacy until all raw microphone channels and power/signal paths have been physically tested, including hostile-software and service-power cases. The core/playback path should remain operating during cutoff; capture recovery needs measurement.

## Other carried work

- Implement native CM5 power-button behavior, peripheral domains and recovery from the preserved official CM5IO reference; verify pins and power sequencing.
- Determine the compact USB-C contract, startup gating, eFuse/inrush/OVP/TVS behavior and simultaneous-load envelope.65W remains a qualification candidate, not a proven requirement or sufficient rating.
- Complete the driver/crossover/load and enclosure placement work within the accepted preferred size and broad horizontal-coverage goal. Filter, excursion, cooling, RF and physical travel checks remain explicit.
- Complete the parts/cost model as the schematic-derived quantities and mechanical bundles become concrete. The£330.94 priced subset and fee sensitivities remain incomplete; never substitute them for an all-in quote or a spending approval.

Stage2 produces a pin-checked editable hierarchical KiCad schematic, readable review PDF, calculations and genuine ERC reports. Routing and manufacturing belong to later stages. No repeated Stage1 signoff is required; a material change to sound, size, privacy, power format or cost expectations should be presented as one concrete creator decision.
