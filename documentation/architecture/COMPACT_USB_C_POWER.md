# Compact wall-adapter power review

26 November 2026. **The previous large 19V/90W brick is withdrawn as the default recommendation.** The creator objected to its size and questioned the 90W capacity, describing the expected small wall adapter/cable arrangement. This is a recorded product constraint/preferences correction, not approval of a specific USB-C circuit, charger, reduced performance or new rating. No purchase is authorized.

## What produced 90W

The original calculation reserved12.5W for CM5 design capacity,3W for the unmeasured microphone core,7.2W for a legacy LED comparison and2W for other electronics. Assumed converter efficiencies and **30W continuous electrical audio output** gave62.04W input; an additional chosen20% margin gave74.44W. Selecting a90W catalogue adapter was a conservative engineering proposal. It was not a measured90W system requirement, typical listening consumption or proof that90W is necessary for the target sound. The capacity estimate did not require the particular large desktop-brick shape.

The original brief's external-certified-adapter/no-internal-mains requirement is compatible with a small USB-C wall charger. It does not prescribe a laptop-style brick. USB-C power input would not reinstate the omitted USB accessory-host port; any programming/recovery data routing remains a separate decision.

## Reproducible sensitivity review

Run `scripts/compact_power_options.py`: [results](../../reports/calculations/compact-power-options.json), [log](../../reports/calculations/compact-power-options.log). All CM5/microphone/carrier allowances and efficiencies remain explicit unmeasured assumptions. The20% margin is a chosen design screen, not a mandated universal factor.

| Conditional scenario | Calculated input | With chosen20% margin |
| --- | ---: | ---: |
| Original lighting allowance,20W continuous audio | 50.67W | 60.81W |
| Current LED published working-current arithmetic,20W continuous audio | 47.47W | 56.97W |
| Current LED working-current arithmetic,25W continuous audio | 53.15W | 63.78W |
| Illustrative1.5W lighting cap,20W continuous audio | 44.34W | 53.21W |

These show why a **compact60–65W class** deserves investigation, and why lower power may be possible after verifying the actual operating envelope. They do not establish60/65W sufficiency under every condition. Published LED working current is not a guaranteed maximum; a proposed lighting cap must be defined and verified, not assumed approved.30W continuous amplifier output and brief music peaks are distinct requirements. Do not quietly lower the approved music-quality target or confuse amplifier watts with sound quality.

## Primary manufacturer comparisons

- [Google Nest Audio specifications](https://support.google.com/googlehome/answer/7072284?hl=en) list a30W power adapter. [Google regulatory information](https://support.google.com/product-documentation/answer/9851803?hl=en-gb) identifies24V/1.25A for Nest Audio. This is an adapter rating, not30W acoustic output.
- [Apple HomePod mini specifications](https://support.apple.com/en-by/111914) list a20W adapter supplying9V/2.22A. This is the **mini**, not a full-size HomePod; no Ari performance equivalence follows from its rating.
- [Anker UK A2663](https://www.anker.com/uk/products/a2663), reviewed26November2026, advertises a65W USB-C wall charger with20V/3.25A output and dimensions **3.6×4.2×4.2cm**. Whether plug projections are included in that quoted envelope was not established. The page displayed£24.99 with cable excluded; no checkout, live stock, exact UK order suffix, tax basis or applicable certificate verification was completed. This is a format/availability research example, not a selected purchase or project total.

## USB-C architecture research

A USB-C socket alone does not obtain the required voltage. A sink controller must negotiate a suitable power contract before enabling the main loads. **STUSB4500QTR** is a research candidate: [ST manufacturer datasheet](https://www.st.com/resource/en/datasheet/stusb4500.pdf), **DS12499 Rev8 November2022**, documents standalone negotiation from configurable NVM, up to20V/5A and aQFN24 exposed-pad4×4mm package. This is the4500 PD controller; the4500L5V-only product is not equivalent. Source retrieval/hash status is in the [retrieval record](../../reports/sourcing/usb-c-power-retrieval.json).

Before a USB-C design is committed:

1. Establish the real concurrent CM5/audio/microphone/lighting operating envelope and any proposed operating caps; keep normal music and worst-case continuous signal testing separate.
2. Choose a power profile/current and compatible certified UK charger/cable; review current-rating/e-marker behavior and connector temperature/voltage drop. Do not promise compatibility with arbitrary phone chargers or full power through every cable.
3. Budget PD controller/power-path losses, protected-rail capacitance, inrush, fault current and transient let-through. Recalculate eFuse settings/thresholds and regulator/amp stress for the chosen20V profile and its tolerance. The previous19V calculations and4.02kΩ current-limit proposal are historical starting points, not validated PD settings.
4. Keep the full system disabled during default5V, inadequate profiles or failed negotiations; verify disconnect, renegotiation and restoration without repeated brownout/boot loops. Negotiation must work before Linux boots.
5. Preserve microphone hardware privacy, all audible-source AEC reference coverage, normal shutdown and the approved automatic restoration behavior.

A final wattage, connector, input circuit and complete cost remain open. Compact wall format is the direction now being researched; the unapproved90W desktop adapter is not the current default and its£54.94 observation must not be charged into a new baseline total.

Further work: [USB-C input proposal](USB_C_INPUT_PROPOSAL.md) records controller gating behavior, the TPS259470ARPWR comparison and cable/protection-loss calculations. It does not establish a final rating.
