# Feasibility, bring-up and physical validation plan

**CM5 migration status — 25 November 2026:** CM5104032 wireless / 4GB / 32GB component direction is approved. CM4-specific interfaces, power/current allocations and tests retained below are earlier research requiring CM5 review. They do not establish CM5 pin compatibility, supply sizing or thermal performance.

Status: **planned; no Ari hardware has been built or tested**. This is a Stage 1 test framework to refine alongside the schematic and independent review. Record board/assembly revision, exact BOM substitutions, firmware/image/kernel, adapter/cables, instruments/calibration, conditions and raw results for every run. Never change a failed result into a pass without new evidence.

## Equipment and responsibility

| Level | Equipment / skills | Appropriate work |
| --- | --- | --- |
| Creator, ordinary bench | Magnifier, suitable DMM, known Wi-Fi network, Bluetooth peer and USB programming host, Linux logs, thermometer, known tracks | Visual/unpowered checks, functional interfaces, controls, coarse temperature and software behavior after safe initial bring-up |
| Creator with instructed setup | Adjustable current-limited isolated DC bench supply, oscilloscope/logic analyser, correct probes, dummy load and safe test fixture | Initial rails, current/transients, I2S/USB debugging, supervised privacy measurements; get help if unfamiliar with probing |
| Audio/electronics specialist | Differential probe, Class-D-aware measurement/filtering, audio analyser or calibrated sound-card rig, non-inductive power loads, measurement microphone, impedance fixture/DATS-equivalent | Floating amplifier measurements, THD/clipping, filter validation, electroacoustic parameters and tuning |
| Specialist/lab | Thermal camera/thermocouples, controlled ambient, EMI receiver/LISN and relevant fixtures, ESD/surge equipment | Thermal characterization and EMC/ESD pre-compliance; product qualification separate from this prototype plan |

Do not earth-ground either BTL speaker output with a conventional oscilloscope clip. Current-limited DC input does not protect every signal pin from a probe short. No internal mains work is part of this project.

## A. Pre-schematic feasibility gates

1. **Exact mic interface:** obtain module revision/schematic or an independently checked sample; verify FPC contact orientation and all 24 nets, microphone VDD, every unused data/GPIO contact and alternate power paths. Identify exact MEMS microphones. Do not use a Wiki picture as a release pinout.
2. **48kHz clocks:** prove chosen Flex slave firmware, CM4 master BCLK/LRCLK, MCLK arrangement, I2S word/slot width, capture routing and control bus. Use logic-analyser decoding and analogue probing for voltage/edge integrity. No other clock source may drive the same net.
3. **Linux full duplex:** freeze OS/kernel/configuration and demonstrate one card with concurrent playback amp and capture module, restart/underrun recovery and no port contention. Record any driver/configuration blob dependencies or proprietary tool access requirements.
4. **Reference coverage:** inject one identifiable waveform per source path (music, TTS, radio, Bluetooth, multi-room and alerts), compare final samples/reference and audible output. Confirm mono left-channel assignment. Quantify delay and ensure it lies within configured AEC bounds.
5. **Privacy prototype:** verify the actual isolation parts/switch truth table and power sequencing on a test fixture, including all backfeed paths. Demonstrate that mic isolation preserves core reference and music, and characterize unmute reconvergence. These tests close evidence gaps; they require no bare-XMOS integration.
6. **Acoustics:** measure sample T/S values and test sealed/PR enclosures with known net volumes, using a protected external amplifier if useful. Compare linear model to excursion/impedance/response; choose final topology before committing the amplifier section.
7. **Compute capacity and module power:** run representative concurrent playback, wake processing, local/LAN speech, networking and GPIO load; record CPU/memory, wake/STT latency, xruns, temperature, connector load/current peaks and throttling. Qualify the actual mated connector's current envelope and permitted assembly reflow profile. A 3A supply reservation does not approve 3A through contacts rated 0.3A each. Choose CM5 if the agreed CM4 workload fails, with a separate connector/power review.

Hardware procurement/loan arrangements require creator action or explicit spending authorization; none are assumed complete.

Compact USB-C input follow-up26November: first establish exact simultaneous load measurements and any explicitly agreed operating caps, then verify negotiated profiles/cable identity, default5V/inadequate-source load gating, inrush, PD-current limits, cable drop/temperature, charger derating, disconnect/renegotiation/brownout recovery and power-restoration behavior. Compare continuous sine tests separately from music peaks. The prior90W allocation is not a measured requirement and its old input-current settings must not be reused unchanged.

Power selection follow-up: the [component study](../calculations/POWER_COMPONENT_STUDY.md) provides starting values, not passed bench results. Check converter regulation including noise at the module pins, actual L/C bias and temperature, load-step stability and short-circuit saturation. For the input stage, test DC UVLO/OVP separately from fast-transient let-through with the final adapter/cable and protected fixture; record the peak voltage seen by both amplifier and buck. Check both blocking/pulldown FET timing, inrush, pulse current, repeated brownouts and downstream discharge. Native button-off must also disable auxiliary loads without signal backfeed. No surge or wrong-adapter immunity is established by the divider arithmetic.

Auxiliary/amp follow-up: use the [domain/support proposal](../architecture/AUXILIARY_POWER_AND_AMPLIFIER.md) to test CM5 and auxiliary rails in every power order, TXU0104 OE/high-impedance transitions, all I2C/FAULT/SDOUT/Flex backfeed paths, switched-5V boot/inrush/short-circuit behavior and EEPROM halt/restoration settings. Measure amp startup/hard-clipping current and effective output inductance at peak; compare loaded filter response with the ideal estimate. Record the actual6ms-or-longer normal shutdown requirement for the chosen gain/ramp settings. No prototype pass is implied by adding these tests.

26November follow-up: qualify new Bourns4.7/10µH footprints, loaded/hot inductance, DCR/core heating and buck stability. For [WS2812B-2020-V6/TXU0101](../architecture/LED_RING_SELECTION.md), verify supplied revision/orientation, true SPI-divider rate and receiver-level T0H/T0L/T1H/T1L/bit/reset intervals against the retainedV1.4 table. Test a continuous24-pixel frame, OE/rail collapse, brightness/night-mode/current, EMI/audio coupling and diffuser temperature. Do not substitute a generic WS2812 timing recipe or count the ring as the independent privacy indicator.

## B. Assembly and unpowered inspection

Inspect revision markings, solder joints/bridges, polarity, exposed-pad solder, connector orientation and mechanical stand-offs against reviewed assembly drawings. Inspect module sockets with magnification before fitting a Compute Module. Confirm no screw/insert can touch copper or the antenna keepout.

With adapter and service USB disconnected, check input-to-ground/rail resistance, continuity and polarity, reverse FET orientation, fuse value, no bridge between speaker outputs/ground, microphone VDD disconnect and cable orientation. Capacitor charging affects DMM readings; compare to expected circuit behavior, not an arbitrary universal resistance threshold. Discharge safely between tests. Do not fit the expensive module or loudspeaker until early rail checks permit it; use no-load/known-load fixtures that respect regulator minimum-load and sequencing requirements.

**Stop** for unexplained shorts/low resistance, wrong polarity/part, incomplete privacy boundary or uncertain probe point. Record findings and repair/reinspect before power.

## C. Initial current-limited power-up

Use a bench DC supply, amplifier held disabled, ring off, no external USB load and initially no Compute Module. Set voltage/current limits from the reviewed circuit's expected idle/inrush and UVLO behavior; do not ramp slowly through a regulator's unstable startup region or choose a limit that causes indefinite hiccup without understanding it. Monitor current/temperature and use brief staged energization.

Verify protected input, OVP/UVLO states, always-on controller, 5V/3V3 rails, no backfeed, monotonic startup, PG/enable logic, ripple and overshoot. Apply controlled load steps before fitting CM4. Record voltage at both regulator and module connector. Check rails remain inside **all** applicable recommended limits including transient tolerances, not just below absolute maxima. Stop immediately for unexpectedly high current, hot parts, smoke/odor, oscillation, excess ripple or wrong rail.

Fit CM4 after disconnecting power; repeat inrush/rail checks at controlled limits that accommodate legitimate boot peaks. Boot with amplifier disabled. Confirm GPIO_VREF/power-domain behavior and no peripherals energize module pins before allowed power sequence. Then enable hub, microphone and LED branches one at a time.

## D. Digital/connectivity/control functions

- Boot logs, exact OS/eMMC identity, filesystem health, watchdog and restart behavior; repeated cold/warm boot. Verify approved automatic startup when power returns after an outage, including repeated interruptions and distinction from normal button shutdown.
- eMMC flashing/recovery from a host through the intended dedicated path, with boot strap asserted. Check exclusive hub disconnection, correct VBUS sense/isolation and no host/DC supply contention. Test recovery after deliberately interrupted software updates only on backed-up disposable images.
- Wi-Fi/BT connectivity and coexistence inside the enclosure, with representative driver/heatsink placement. Ethernet is excluded by creator decision on 25 November 2026; verify manufacturer-required handling of unused module PHY pins.
- USB enumeration, supported default current and port current limit/fault recovery. A programmable load/test device is needed for overload tests; do not use an expensive peripheral as a sacrificial short fixture.
- Every GPIO button/encoder direction and push action, bounce/rapid turns/held input at boot, activation and software mute, click sequences, factory-reset arming/cancel/hold and user-data policy.
- Ring colors, all-pixel white, worst-case brightness/current, night mode, power-cycle state and no audio interference. Verify level shifter/data behavior with LED rail off. Hardware red privacy indication must remain visible independently.
- UART access and test-point labeling, with 3.3V logic only. Avoid powering the system from a USB-UART adapter's supply lead.

## E. Amplifier/electrical audio tests

First use a rated non-inductive load and differential/Class-D-appropriate instrumentation. Verify PBTL configuration, LC filter topology, mute/PDN sequencing, no destructive DC differential output and safe startup/shutdown/recovery. Measure filtered output noise, gain, frequency response, clipping, THD+N versus power at 1kHz and representative low/high frequencies, supply rejection and fault behavior. State analyser bandwidth/filtering and load temperature.

Record output at 0.1%/1% THD+N and clipping, adapter voltage, current, amp/buck/filter temperatures and any thermal foldback. Start at low power; increase only while device, load and probe limits remain satisfied. Current-limit/short/DC-protection verification needs an engineer-designed fixture; do not short a playing amplifier by hand.

With loudspeaker attached, begin at low level and apply initial conservative protection. Never start with full-power bass sweeps. Check coil/PR excursion, mechanical noises, polarity, terminal clearance, buzz/rattle and air leaks. Validate limiter behavior before raising level.

## F. Microphone privacy and AEC

Test all four raw microphone channels in addition to processed channels. Normal operation must first prove each channel responds to an identifiable acoustic source; silence caused by an unopened stream or dead microphone is not privacy evidence.

For physical cutoff, record microphone supply decay/time, steady residual voltage, clock/data/GPIO isolation, indicator state and fresh raw/processed output. Try host and XMOS unmute/GPO commands and deliberately configured host outputs using a controlled test setup. Cover normal boot, halted Linux, crashed application, core reset, ring disabled, USB service connection, disconnected control cable and relevant power-domain permutations. Check old buffered data is not confused with live acquisition. Independently review circuit/netlist against the measured result.

Verify playback quality, amp state and reference clocks/data remain stable while microphones are electrically off. Re-enable and measure capture recovery/AEC convergence, transient noises, wrong channel maps and lost frames. Repeat many switch cycles to expose bounce/state issues. Inject switch/contact/indicator failure cases only using a reviewed fault fixture; document whether red means switch command or verified rail state.

AEC/wake evaluation: use a known speech/music corpus, fixed source SPL/positions, 1/3/5m distances and four azimuths. Cover quiet, music only, near speech only, double talk, TTS, mixed sources and fast volume changes. Measure ERLE where meaningful in far-end-only segments, residual echo, speech distortion, false wakes and wake success while music plays. Noise gates/silencing must not be mistaken for good double-talk cancellation. Compare different music levels and record where ducking is needed. Manufacturer "5m" marketing is not an acceptance result in this enclosure.

## G. Acoustic enclosure and tuning

Measure driver T/S/impedance, actual net volume and leaks. Measure PR added mass, travel clearance and symmetric behavior if paired; confirm tuning with impedance/nearfield methods. Measure on-axis and horizontal/vertical off-axis response, bass limits, distortion versus frequency/SPL, step/latency where useful, grille losses and compression at warm coil temperature. Tune EQ/high-pass/limiters using measurement; keep every configuration version with raw traces.

Run level-matched listening comparisons with the agreed commercial reference, including speech and several music types/positions. Report objective and perceptual outcomes separately. A larger/two-way acoustic design needs crossover, load/gain, phase and total-power review before using a revised PCB.

## H. Sustained load, shutdown and reliability

Run agreed normal and bounded maximum CPU/audio/ring/USB/network combinations at room ambient then the proposed 35°C ambient, with the actual closed enclosure. Use thermocouples/thermal camera on relevant ICs, inductors, connectors, module/heatsink, driver motor and nearby PETG. Log input power, rail minima, clipping/foldback, temperatures, throttling, xruns and resets until thermal equilibrium, then for a defined endurance period (proposed 24h functional run and 72h mixed-workload soak).

Test normal soft shutdown/acknowledgement, repeated cycles, forced hold, hung service, undervoltage and DC unplug/replug using backed-up disposable data. Verify amp mute, shutdown timing, recovery and eMMC/filesystem state; no outage hold-up is presumed. Add adapter/cable/connector tolerance and worst-case load tests. Record every anomaly; a short successful boot is not reliability validation.

## I. Independent review and release evidence

Reviewer should receive requirements/decision status, exact source revisions, pin-checked schematic PDF and editable CAD, BOM/alternates, calculations/power/thermal/audio/privacy details, board stack-up/constraints and per-layer layout images, ERC/DRC raw reports with exception justifications, mechanical/CAD and manufacturing/BOM/CPL maps. Ask specifically about privacy backfeed, clock/MCLK/ASoC design, eFuse/TVS SOA, 5V tolerances/current limit, PBTL/filter stability, connector land patterns, RF/thermal placement, acoustic protection and software-controlled failure modes.

Stage 1 contains only research and reference diagnostics. Stage2 Ari schematics now exist as an unvalidated draft. Layout/manufacturing files, engineer sign-off and the test measurements above remain future work after the relevant approvals.

## J. Proposed USB-C input qualification

Before connecting CM5, verify the exact programmed/read-back PD NVM profile using suitable PD analysis and rated electronic loads. Capture default5V, sufficient20V, inadequate20V current,9V/15V-only sources, both cable orientations,3A and5A-marked cables, powered multiport source changes, PD hard reset/renegotiation, unplug with charged load capacitors and repeated restoration. Test that main rails stay off without the required contract, including the controller POWER_OK detachment retention case. Verify independent voltage/fault inhibition, unpowered logic levels, I2C backfeed, safe indication and approved automatic restart without persistent boot cycling.

Measure voltage/current at charger, receptacle and protected rail: sustained and transient contract current, cable/contact drop and temperature, eFuse loss/threshold error, startup capacitance/inrush, overload timer behavior and source hiccup. Capture plug-in overshoot, OVP let-through and rail discharge with appropriate rated fixtures; compare to every device's operating/absolute limits and TVS/SOA evidence. Review the23V candidate-eFuse operating ceiling. Do not substitute headline3A current setting or typical timing for measured bounded behavior. Repeat full CPU/audio/microphone/lighting and closed-enclosure testing with the actual charger/cable pair. These tests have not been performed.


## K. Stage2 qualification additions —27November2026

These are proposed procedures, not observed results. See the [PD circuit review](../stage2/USB_POWER_REVIEW.md) and [supplier reply review](../sourcing/SEEED_REPLY_REVIEW_2026-11-27.md).

- Keep R1101 absent while first powering/programming STUSB4500. With approved rated fixtures and no CM5/load attached, confirm Q1101 inhibition under default/blank/reset configurations; verify the generated NVM image by independent readback, then power cycle and verify configuration/status again. An independent engineer may temporarily bridge the link for controlled dummy-load qualification with main loads disconnected; permanent population follows successful tests. Do not fit it for normal operation on the strength of a software write-success message alone.
- Qualify the candidate run configuration against no source,5/9/15V-only, insufficient-current20V and sufficient20V sources; capture actual BCLK-independent power gating, reset, detach and transient sequences. Test the buck's enable and5V startup ordering alongside eFuse input/output/AUXOFF; do not assume AUXOFF guarantees buck-off while unpowered.
- Measure actual raw/protected capacitance, discharge current/voltage and resistor pulse temperature. Compare both discharge paths and programmed durations, including partial power and charged-output reconnect. Verify source-current behavior across RILM tolerance and shortest-ITIMER transients; retain the existing source-load/performance hold.
- Before any high-energy fault test, have the independent engineer review raw-side TVS/fuse/ESD, source limitations, fixture ratings and eFuse/controller operating/absolute limits. OVLO cannot protect its own input or the upstream ST VDD. Use appropriate specialist equipment and controlled loads.
- Use TP801/TP802 to verify the Flex3.3V microphone supply before and after the physical cutoff; use TP803 to observe isolation control. Test all raw capture channels and every signal/GPIO backfeed path, even the GPIOs Seeed says are currently unused. A glowing red indicator alone is not an isolation measurement.
- Capture actual48k I2S BCLK/WS/SDIN/SDOUT: clock ownership, WS-to-MSB offset, edge/polarity, slot/sample width and both slots in each direction. Establish exact-binary no-MCLK behavior rather than extrapolating from the16k XIAO example. Preserve board/firmware identity and trace files.
- On unmute, measure supply ramp, PDM duty/edge/loading and microphone/AEC settling. Infineon's20/50ms entries are typical at stated test conditions, not a guaranteed3.3V recovery deadline. Check array temperature with margin below the3.3V-related70°C absolute ambient limit; qualify real current rather than multiplying the1.8V current table into a3.3V worst-case claim.
