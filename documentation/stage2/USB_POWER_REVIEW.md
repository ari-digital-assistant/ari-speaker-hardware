# USB-C power circuit review —27November2026

**Draft0.2.2 qualification circuit, not a manufacturing release or approved power rating.** This replaces the deliberately open power worksheet. The actual editable connections are on sheets10–12; previous exports/ERC reports remain in their timestamped directories. Read the [current schematic review](SCHEMATIC_REVIEW.md) for the latest PDF, netlist and every remaining finding.

## Circuit behavior

Raw USB-C VBUS supplies STUSB4500 and TPS259470A IN. STUSB4500 negotiates before Linux. A separate TPS70933DBVR supplies only the3.3V programming/pull-up domain; its enable is left floating as explicitly allowed by TI, never tied to20V. Internal ST regulator pins remain decoupling-only.

Q1101 pulls the eFuse EN/UVLO node low when the permission signal is not asserted. R1102 biases that inhibition from raw VBUS; it does not depend on Linux or on the service regulator starting. With a verified controller configuration and fitted run link, `VBUS_EN_SNK` low removes inhibition. A separate resistor divider then admits only the intended voltage range; OVLO remains a separate high-voltage cutoff input.

**R1101 is DNP in the schematic and exported netlist.** It disconnects the controller output from the permission node during initial programming. The unprogrammed/default controller therefore cannot enable the main loads through that output. Do not fit R1101 until NVM readback, selected source/current, bias/ramp tests and independent review are satisfactory. For controlled qualification, an independent engineer may use a temporary test bridge only after NVM verification, with CM5/amplifier loads disconnected and rated current-limited fixtures. Permanently populate the link only after those tests pass. This assembly interlock is internal service work, not a new user-facing product control.

Use only PDO1=5V for negotiation plus PDO2=20V for the qualification profile, `POWER_ONLY_ABOVE_5V=1`, and no lower-voltage high-power PDO. Under ST Table6 this makes `VBUS_EN_SNK` require attachment and a PDO2 explicit contract. Unlike `POWER_OK3`, this is the controller's power-path output and deasserts on detach. Unused POWER_OK/ATTACH outputs are intentionally NC; no20V pull-up is applied to a low-voltage status pin.

The [profile](PD_QUALIFICATION_PROFILE.json) is a list of desired settings, **not a generated or verified40-byte NVM image**. Current3.25A is a65W qualification scenario, not creator approval of65W or a reduced audio limit. The original vendor NVM example/API at pinned commit `55d1109e7ef0cffc2ffef2494095d23306594601` is retained under [references](../../references/reference-designs/stusb4500-nvm-upstream). It was not executed, installed or programmed. Do not flash its example sectors into Ari. Generate a configuration using the documented ST tooling, retain its exact bytes/hash, program with the run link absent, reset and independently read back/verify before enabling the load path.

The external service header has GND, target3.3V reference OUT, SCL, SDA, ALERT and RESET;4.7k pull-ups are local to the target. It is a dedicated bus, **not galvanically isolated**, and has no connection to CM5's I2C bus. Use an open-drain3.3V programmer that does not drive unpowered target pins. Fit no external power source to the reference-output contact. First program using a5V-only source with R1101 absent. Connector/fixture details remain to select.

The eFuse's AUXOFF output and D1101 clamp the existing buck EN during the input-output ramp, delaying CM5 until inrush has completed. BAT54H pin1=cathode to AUXOFF, pin2=anode to BUCK_EN. The diode's temperature/current drop and AUXOFF levels require qualification. **AUXOFF may reach1V when unpowered, so this arrangement does not guarantee immediate buck shutdown during capacitor rundown.** It is a startup-ordering candidate, not an outage hold-up or guaranteed power-fail circuit.

## Reproducible calculations and limits

Run `python3 scripts/stage2_usb_power_checks.py`; [JSON](../../reports/stage2/usb-power-checks.json), [log](../../reports/stage2/usb-power-checks.log). These are DC arithmetic and72 idealized state cases, not SPICE, PD-protocol validation or hardware measurements. Divider bounds include specified comparator thresholds,0.1% resistors and ±0.1µA input leakage; they exclude Q1101 leakage and dynamic behavior.

| Screen | Result | Limit |
| --- | --- | --- |
| UVLO140k/10k | Rising17.698–18.393V | Blocks5/9/15V in the stated DC screen; does not prove NVM or controller behavior |
| OVLO169k/10k | Rising21.119–21.950V | Static trip only; cutoff delay/transient let-through not bounded |
| OVLO falling |19.207–20.031V | Following a fault, ordinary20V can remain inside hysteresis; unplug/reset recovery must be tested |
| RILM1.13k/0.1% | Nominal2.950A; modeled2.653–3.249A | Approximate ±10% threshold model; shortest ITIMER response still permits transients |
| CdvdT10nF | Nominal0.2V/ms;20V ramp100ms | TI equation13 nominal; waveform/thermal/SOA/load qualification required |
|440µF load screen | Nominal88mA capacitive inrush,0.88W average eFuse charging loss,0.088J | Capacitance is a chosen allowance, not measured maximum; buck inhibition and actual ramp matter |
| Raw-side1k discharge resistor |22.22mA at22V with−1%R | Below ST's50mA VBUS_VS_DISCH limit; resistor sees0.489W initially |
| Protected-side470R discharge resistor |47.28mA at22V with−1%R | Below DISCH500mA limit; resistor sees1.040W initially and must tolerate pulse energy |

The former direct raw-VBUS connection to ST pin18 was wrong: its internal discharge requires a series resistor. R1205 now provides1k between raw VBUS and the sense/discharge pin. R1206 connects protected bulk voltage to DISCH through470Ω. Their exact pulse-rated MPNs/packages remain TBD; the470Ω part requires at least the drawn2W candidate rating plus the actual pulse/temperature check.

At22V/440µF the protected discharge stores0.1065J and nominally reaches0.8V in0.685s; chosen +20%C/+1%R gives0.831s. The candidate maximum zero-volt discharge setting is15×84ms=1.26s **typical**. This is a useful screen, not a guaranteed timing pass: internal discharge resistance, residual loads, source/cable capacitance and timing tolerance still need measurement.

**The source-load envelope remains open.** At the low current-limit corner,2.653A is below the previous25W-audio simultaneous-load scenario's nominal2.730A source demand. Selecting this current setting cannot silently impose a lower audio performance ceiling. Resolve measured/defensible computing, lighting and amplifier demand, cable/adapter tolerance and margins before freezing the contract/current resistor. Complete prototype pricing remains outstanding.

**Raw-side overvoltage remains a protection hold.** The eFuse cannot protect its own input or the upstream-connected ST VDD. A21.95V OVLO trip is not an upper bound on raw VBUS. Select and coordinate the receptacle, fuse, TVS/ESD and fault-energy path against all raw-side operating/absolute limits and source behavior. No generic20V TVS is adopted on its label alone. Short-circuit pulses, clamp temperature, source-current compliance, reconnect and cable transients have not been validated.

## Manufacturer evidence

- ST [DS12499 Rev8, November2022](../../references/datasheets/stusb4500.pdf), now successfully archived from ST's regional host after the main-host timeout. SHA256 `82d6080e6d3e994f0969f4f018039d1f0871db9f6793c80c09e63e80325029e8`. Sections2.2.5/2.2.10/2.2.12 and Tables16/20/21 distinguish discharge paths, contract behavior, voltage limits and settings.
- TI [TPS25947 SLVSFC9C, May2026](../../references/datasheets/tps25947.pdf): exact470A pins, UVLO/OVLO/leakage, RILM/slew equations, ITIMER open and AUXOFF behavior.1.2µs OVLO response and400µs current-limit response are typical table values, not universal maximum shutdown guarantees.
- TI [TPS709 SBVS186H, July2021](../../references/datasheets/tps709.pdf): **TPS709** DBV map1IN/2GND/3EN/4NC/5OUT, distinct from709A/B; floating EN allowed and effective output capacitance≥2.2µF. SHA256 `8ac3e060d3902febc8f87c9bdd4ce8948f3d18d9d0a9ef723b343802cce67163`.
- onsemi [MMBT3904LT1/D Rev15, September2026](../../references/datasheets/mmbt3904lt1.pdf):1B/2E/3C and bias/rating data. SHA256 `bd951679d798d00f69bba96478b94383aaaf5ec6f1e8252cdde2ab2411b612aa`. The low-current/temperature inhibit condition still needs qualification.
- Nexperia [BAT54H v4,8October2024](https://assets.nexperia.com/documents/data-sheet/BAT54H.pdf):1K/2A and forward-voltage data were primary web-reviewed. Local retrieval returned403; no downloaded PDF/hash is claimed. Exact order suffix and full-temperature clamp margin remain open.

No source protection approval, manufacturing readiness, physical validation, additional supplier communication or spending follows from these calculations.
