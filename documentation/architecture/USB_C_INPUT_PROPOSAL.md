# USB-C input: bounded Stage 1 proposal

26 November 2026. Research proposal, not an approved schematic or a purchase list. The creator's compact wall-plug preference is recorded; neither a final wattage nor an audio/lighting reduction has been approved. This develops the [compact adapter review](COMPACT_USB_C_POWER.md).

## Working architecture

Compact certified UK USB-C PD wall adapter → matched C-to-C cable → power-input receptacle/ESD protection → autonomous PD negotiation and hardware-gated protected input → existing amplifier and 5V converter domains. Negotiation and fault inhibition must operate before Linux. The external connector supplies power; the approved omission of an external accessory-host port remains in force.

Investigate a fixed **20V contract**, comparing **3A/60W** and **3.25A/65W**. These are research profiles, not frozen requirements. Do not add an automatic lower-power playback mode without defining its behavior and obtaining approval of any resulting product compromise. An inadequate/default5V source should leave the main loads off with a clear status indication; the exact indicator supply and implementation remain open.

## Controller and gating evidence

**STUSB4500QTR**, QFN24 exposed-pad4×4mm, remains the autonomous controller candidate. Primary [DS12499 Rev8, November2022](https://www.st.com/resource/en/datasheet/stusb4500.pdf), sections2.2.8–2.2.10 and3.3, was web-reviewed on26November2026. Local PDF retrieval timed out from both ST domains; **no original-file hash is claimed**. Preserve that gap until the source is successfully retained. The [official STEVAL-ISC005V1 schematic pack](https://www.st.com/resource/en/schematic_pack/steval-isc005v1_schematic.pdf), version1.0 listed19April2018, is the reference route, not an Ari design; its local retrieval also timed out. Reference circuit topology and component values are not yet adopted.

The important manufacturer behaviors are:

- Default `VBUS_EN_SNK` asserts on attachment even at5V. Default NVM is unsuitable for blindly enabling Ari's main rail.
- `POWER_ONLY_ABOVE_5V=1` allows `VBUS_EN_SNK` to require an explicit PDO2/PDO3 contract. A proposal is to configure only the required20V high-power profile, with mandatory5V PDO1 reserved for negotiation. Exact profile count/current/NVM image remain to verify against the programming documentation.
- In `PWR_OK_CFG=10b`, `POWER_OK2/3` identify the corresponding negotiated profile after `PS_READY`. **On detachment these pins can remain asserted until a new attachment/reset.** Therefore `POWER_OK3` alone is not a disconnect-safe enable. Require the controller's attachment/power-path state as well as the correct contract and a valid measured input voltage, with safe default-off logic through reset and loss of supply.
- `POWER_OK3` is low-voltage open drain, whereas `POWER_OK2` and the VBUS power-path driver have different voltage/drive capabilities. Do not connect these interchangeably to the eFuse enable or20V pull-ups. Level translation, inversion, pull-up supply, leakage and unpowered states require explicit circuit review.
- The autonomous algorithm needs matching source voltage and sufficient advertised current. Leave `REQ_SRC_CURRENT=0` for a fixed requirement unless a deliberate power-management design justifies otherwise. Default/fallback5V is not permission to boot Ari.

Programming needs a reproducible NVM image, readback/verification, documented programming interface and a first-power test without CM5. The Linux I2C path must not back-power the preboot negotiation domain. Hard reset, renegotiation, unplugging with charged bulk capacitance, and restoration need captured waveforms; no automatic recovery behavior is proven yet.

## Smaller protection candidate

**TPS259470ARPWR**, TI VQFN-HR10/RPW2×2mm, is a candidate for the USB-C input protection path. Primary **SLVSFC9C, revised May2026**, [retained PDF](../../references/datasheets/tps25947.pdf), [extracted text](../../references/datasheets/tps25947.txt), [upstream](https://www.ti.com/lit/ds/symlink/tps25947.pdf). Exact original hash is recorded in the reference inventory and [retrieval log](../../reports/sourcing/usb-c-input-retrieval-2026-11-26.json).

The `470A` variant combines adjustable overvoltage cutoff, active current limiting, auto-retry and integrated opposing FETs with reverse-current blocking. Its operating range is2.7–23V;28V is an absolute maximum, not an operating or surge-clamp target. Table6.5 specifies45mΩ maximum on-resistance over its stated conditions, yielding0.135V/0.405W at3A as **conduction arithmetic only**. The `472` fixed-clamp variant is unsuitable for a20V pass-through rail: its highest selectable clamp is about13.8V. The `474` is a circuit-breaker variant, not the same active-limit behavior.

This potentially replaces the TPS26631 plus external reverse-protection FET set; it is **not yet a drop-in replacement or a cost saving claim**. Retain the earlier parts/calculations as history, excluded from a future USB-C baseline until topology selection. The TI direct part page displayed out-of-stock and login-to-view inventory on26November; other distributor stock, price and assembly eligibility are TBD.

Crucially, adjustable blanking can pass up to about twice the current threshold before protection acts. Setting a nominal3A threshold would also ignore threshold/resistor tolerances. Neither a3A label nor the eFuse proves compliance with a3A contract. Define a sustained operating-load limit, inrush budget and fault response coordinated with the charger. Determine the resistor/blanking/UVLO/OVLO values after that budget; no current-setting resistor is selected here. A ±10% threshold illustration gives a nominal ceiling of2.727A for a3A upper limit before resistor error, but does not cover allowed transient pulses or prove suitability.

TVS/ESD, input capacitance, hot-plug ringing, cutoff delay/let-through, MOSFET SOA and source fault cases remain open. The23V protection IC operating ceiling makes transient coordination especially important. The earlier19V UVLO/OVP resistors and4.02kΩ current setting are **not carried forward**. A20V-standoff TVS is not automatically suitable merely because it says20V.

## Cable and receptacle

The [USB-IF Type-C Release2.0, August2019, table3-1](https://www.usb.org/sites/default/files/USB%20Type-C%20Spec%20R2.0%20-%20August%202019.pdf) explicitly requires electronic marking for cables rated above3A. This is historical primary evidence for that distinction; current implementation/compliance must also consult the [current specification route](https://usb.org/usb-type-cr-cable-and-connector-specification) and applicable updates. The historical PDF's local retrieval returned403; no downloaded hash is claimed.

- 20V×3A=60W: use a suitable3A-or-better cable.
- 20V×3.25A=65W: requires a5A electronically marked cable; a normal3A/60W cable does not unlock65W just because the adapter advertises65W.

The supplied charger/cable pair must support the selected fixed20V profile. A multiport charger's total nameplate rating is insufficient evidence of the available port contract when other ports are used.

**Amphenol GSB1C411101DSHR** is a receptacle research lead: the [manufacturer page](https://www.amphenol-cs.com/product/gsb1c411101dshr.html) describes a power-only, right-angle top-mount SMT part,1.68mm center height,5A,40mΩ maximum contact resistance and10000 mating cycles. The same page contains generic480Mb/s fields; do not infer data pins from those. Its [exact drawing](https://cdn.amphenol-cs.com/media/wysiwyg/files/drawing/gsb1c411101dshr.pdf) is the controlling next check for contacts including both CC paths, actual power-terminal arrangement, operating voltage, dimensions and footprint. Direct download returned403 and the drawing was not sufficiently inspected to adopt pins or geometry. **Not selected**, no quantity/price/stock claim; retain connector asTBD until this is resolved. The100V AC dielectric test on the web page is not a continuous working-voltage rating.

## Loss-aware sizing

Reproduce `python3 scripts/usb_c_input_study.py`; [results](../../reports/calculations/usb-c-input-study.json), [run log](../../reports/calculations/usb-c-input-study.log). It retains the explicit unmeasured workload assumptions from the compact review and adds a chosen0.150Ω external cable/contact loop plus the eFuse's0.045Ω bound. The external loop is a sensitivity assumption, not a USB specification limit or measured cable; it already includes contacts. A19V low-source stress is also an assumption, not a verified charger tolerance. Separate PD/path components and dynamic effects still need analysis.

| At nominal20V | Source demand with added resistive loss | With chosen20% margin |
| --- | ---: | ---: |
|20W continuous electrical audio |48.62W /2.431A |58.35W |
|25W continuous electrical audio |54.61W /2.730A |65.53W |
|30W continuous electrical audio |60.63W /3.031A |72.75W |

These are scenarios, not an approved20W audio cap or measured demand. The25W scenario slightly exceeds65W after the chosen margin; the30W scenario exceeds60W even before margin. At19V, the20W scenario plus the same margin also exceeds a3A contract's57W at that voltage. Thus neither60W nor65W is established as sufficient across all conditions. A5W headline difference should not be used as a substitute for actual workload/voltage/current verification. No reduction in sound quality or lighting is silently accepted.

The earlier amplifier-filter startup/current screen at19.76V does not cover a20V source plus tolerance. Re-run amplifier ripple/overcurrent, inductor bias, bulk-capacitor and buck-input stresses at the verified maximum protected voltage, including transient let-through. The original regulator and amplifier working candidates are retained conditionally; none is qualified by the loss arithmetic above.

## Concrete next gates

Resolve the source/drawing archival gaps; compare the exact controller application topology and NVM procedure; qualify receptacle/CC protection and source tolerances; choose the current and inrush limits; include all protection-path losses; then present the charger/cable/behavior choice with coherent prototype costing. Existing audio-clock/privacy gates and the submitted Seeed inquiry remain independent work. No detailed Ari circuit, physical validation or complete cost results from this study.

26November sourcing follow-through: live LCSC C2678061 showed5337STUSB4500QTR atUSD2.8683/1+; C3662799 showed3998TPS259470ARPWR atUSD1.3879/1+. Both MOQ/multiple1. This is separate from TI-direct inventory. The smaller eFuse is now the working USB-C proposal in the architectural BOM; no resistor/transient/current/assembly qualification is implied. A8757 is a costed100W-labelled cable comparison, pending exact5A/e-marker qualification. [Cost ledger](../../reports/costs/stage1-closeout-sources.json).

## Stage2 continuation —27November2026

The [current power schematic review](../stage2/USB_POWER_REVIEW.md) supersedes the open-worksheet status above: raw input/eFuse/permission/programming/discharge connections and candidate values now exist. The ST DS12499Rev8 PDF was successfully retained from the manufacturer's regional host with its SHA256 recorded. The original failed retrievals remain historical evidence. Final rating, NVM image, protection/transient/current and physical validation gates remain open; no performance reduction or spending is approved.
