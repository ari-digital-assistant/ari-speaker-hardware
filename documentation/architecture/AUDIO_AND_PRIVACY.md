# Audio path and physical microphone privacy

**CM5 migration status — 25 November 2026:** CM5104032 wireless / 4GB / 32GB component direction is approved. CM4-specific interfaces, power/current allocations and tests retained below are earlier research requiring CM5 review. They do not establish CM5 pin compatibility, supply sizing or thermal performance.

Status: **ReSpeaker Flex component choice approved 25 November 2026; proposed circuit architecture is not an electrically validated implementation**. Manufacturer interface evidence is available; exact module connector/MCLK details and the isolation circuit require verification before committing affected wiring and before privacy release; these are no longer Stage1 completion holds.

## Stage 1 acceptance update —26November2026

The creator accepted the research-stage answers and alternatives. The digital route below remains the primary proposal. A second supported integration approach is now explicitly carried forward: hostUSB → Flex playback/headphone output → appropriately matched analogue-input power amplifier → passive two-way loudspeaker. The headphone output does not feed TAS5805M directly; a different analogue-input amplifier is needed. Do not use the built-in10W Class-D speaker terminals as a normal line input. See [Stage2 handoff](../review/STAGE2_HANDOFF.md).

The physical microphone interposer is accepted as the research solution: disconnect microphone power and relevant non-ground signals through hardware independent of host/XMOS control, with a separate physical red indicator. The public24-contact table is a design starting point, with connector/orientation/every-path checks before detailed wiring and bench evidence before a privacy guarantee. Seeed confirmation remains useful; it is not a Stage1 completion hold. No alternate circuit is claimed validated.

## Music and AEC signal path

The [XMOS v3.2.1 audio pipeline documentation](https://www.xmos.com/documentation/XM-014888-PC/html/modules/fwk_xvf/doc/datasheet/03_audio_pipeline.html), archived as `references/web/xmos-pipeline.html`, distinguishes 16kHz speech processing from 16/48kHz I2S interfaces. Its AEC reference is mono and uses **left/channel 0**; the right input is ignored. Interface rate alone is therefore not proof of an arbitrary board's music output performance.

Proposed end-to-end path:

1. Music/radio/Spotify client/Bluetooth receiver/multi-room stream/TTS/alerts enter one host render graph. Decode and resample to 48kHz as required.
2. Downmix to mono using `(L+R)/2` for worst-case coherent stereo headroom. Apply volume, fixed EQ, volume-dependent deep-bass reduction (behavior approved 25 November 2026; thresholds/curves unvalidated), subsonic/excursion protection and output limiting **before** the reference fork. A full-scale identical L/R pair must not gain 6dB at summation; EQ boosts need corresponding headroom.
3. Output final mono samples in the left I2S slot; mirror to right or zero right only as confirmed with both devices. CM4 generates common BCLK/LRCLK, proposed 64 BCLK/frame = 3.072MHz, 32-bit slots at 48kHz. MCLK configuration is not assumed (see gate AEC-02).
4. Fan that same synchronous playback data to the **TAS5805M SDIN** and the **Flex XVF3800 reference input**. Verify board-pad names from a revision-specific drawing; generic XMOS chip pin numbers are not a Seeed connector pinout.
5. TAS5805M, configured for **mono PBTL** and left-frame input, drives the output LC filter and floating driver pair. Use fixed gain/flat processing for the initial AEC experiment. This path never goes through the XVF3800 speech postprocessor, its onboard DAC or its small speaker amplifier.
6. XVF3800 samples its four PDM microphones, cancels the reference, beamforms and suppresses noise. Processed speech returns on separate I2S capture data to CM4. The 48kHz host stream does not create >8kHz speech bandwidth from the internal 16kHz speech pipeline.
7. In physical privacy mode the **microphone-side** power and signals are isolated. Flex core, host I2S clocks/reference, digital amplifier and music path stay operating. AEC computation may continue, but there is no meaningful new captured speech to cancel until microphones return.

This avoids two independent sound-card clocks and their drift. A duplicate PipeWire/ALSA stream sent to an unrelated USB microphone sound card is not automatically a synchronized reference; it requires rate adaptation, buffering and delay management. It is a fallback experiment, not the baseline electrical architecture.

## Evidence and unresolved interface checks

| Check | Documented evidence | Current limit / required proof |
| --- | --- | --- |
| AEC-01: full-duplex reference/capture | XMOS pipeline describes I2S input/output, fixed 16/48kHz rate, mono left reference; Seeed Flex supports I2S integration | Scope a real board; confirm exact input/output pad direction, 32-bit framing and selected processed output |
| AEC-02: host master at 48kHz | Flex firmware README at commit `99a5047129c158beb655daf5f38b325ebef0974a` explicitly calls the I2S images slaves; file `xmos_firmwares/i2s/v1.0.4/respeaker_flex_i2s_c48k2ch_v1.0.4.bin` exists in the archived tree | Manufacturer Wiki contains older `inthost`/16kHz wording. Confirm actual BCLK/LRCLK direction and **MCLK source/loopback** for this exact hardware/image. CM4 PCM does not provide a separate, assumed synchronous MCLK pin. If an external MCLK is required, design one coherent clock solution or revise architecture; do not attach an unrelated oscillator |
| AEC-03: Linux multi-codec support | CM4 PCM interface; TAS5805M driver exists in upstream Linux (`sound/soc/codecs/tas5805m.c`, local snapshot) | No exact Raspberry Pi OS image was tested. Need an ASoC card definition for playback amp plus capture processor, clock ownership and dummy/real codec handling. Confirm PBTL config/firmware and boot sequencing |
| AEC-04: correct processing point | Proposed direct fan-out carries identical final samples | Keep dynamic EQ/limiter on host before fan-out. Amplifier nonlinear limiting, clipping, speaker distortion and thermal foldback cannot be perfectly cancelled by a linear reference. Test at realistic loudness; duck music when required |
| AEC-05: all sources | Host mix explicitly includes music, assistant, Bluetooth and alerts | Software bypass routes, independent volume controls and multi-room buffer changes must be prevented/tested |
| AEC-06: return from privacy | Core remains powered | Determine whether clock/data isolation or microphone supply cycling needs algorithm reset/reinitialization; prohibit stale buffered speech being exposed as fresh after unmute |

The full module-to-carrier signal path is **not yet verified**. A draft netlist now exists, but its physical Flex pad/clock/framing boundary remains unqualified and no prototype measurement exists. These are concrete feasibility gates; creator approval of the concept does not close them.

## Why the original circular board is not accepted as-is

The [Seeed circular XVF3800 Wiki](https://wiki.seeedstudio.com/respeaker_xvf3800_introduction/) and [official host-control README](https://github.com/respeaker/reSpeaker_XVF3800_USB_4MIC_ARRAY/blob/c410f94ba366ebb7eab0db27d8f309b072d8a203/host_control/README.md) identify X0D30 as a writable microphone mute-circuit/red-LED control. The firmware changelog v2.1.1 also allows the built-in mute-button action to be disabled. A mute circuit may really exist; these documents do not prove that a physical switch unconditionally overrides firmware or reveal the circuit required to force it safely.

Do not short a driven XMOS output to a switch, assume a test pad disconnects microphone VDD, or infer the four microphones' supply network without the exact schematic. Public Wiki resources supply mechanical drawings/models, not a complete electrical schematic. The original board's available I2S images are currently 48kHz **master** and 16kHz **slave**, a further mismatch for the proposed host-master music path. The USB firmware repository is ahead of the Wiki (v2.1.1 versus Wiki v2.1.0); pin exact firmware evidence instead of treating mutable documentation as a fixed specification.

The onboard AIC3104 DAC and small speaker amplifier are not selected for the main music path. No end-to-end frequency response, distortion/noise, analogue output headroom or music-bandwidth measurement was obtained. The existence of a 48kHz USB image alone does not validate those properties. A separate high-fidelity digital amplifier avoids making music dependent on those unknowns.

## Cutoff alternatives considered

| Approach | Privacy basis | Playback / AEC impact | Disposition |
| --- | --- | --- | --- |
| Stock module mute button / GPIO command | Firmware interprets button and drives control | Usually preserves playback | Rejected as evidence for firmware-independent privacy |
| Modify stock circular board's microphone rail/clock | Could be sound with full circuit access | Could preserve processing/reference | Do not finalize without schematic, revision control and an auditable modification |
| Remove all module power and isolate all USB/I2S/I2C/control paths | All capture hardware unpowered, if backfeed prevented | Direct I2S music can continue; XMOS AEC processor/reference path goes away and must reinitialize | Simpler fallback; explicitly sacrifices the preferred live AEC path during privacy |
| ReSpeaker Flex circular + interposer | Physical supply interruption and isolation at a dedicated microphone-only boundary | Core/reference/music can remain powered | **Recommended for investigation**, subject to gates below |
| Custom PDM mic board on established licensed processor module | Can isolate microphone power/data directly | Good separation possible | Later option; geometry, exact MEMS, firmware calibration and documented processor interface required |
| Bare XMOS integration | Potentially complete custom control | Adds firmware/licensing/high-speed/power risk | Out of scope unless all user conditions for practical integration are met |

Flex manufacturer sources: [Wiki](https://wiki.seeedstudio.com/respeaker_flex_introduction/), [SKU 100005504 product](https://www.seeedstudio.com/reSpeaker-Flex-XVF3800-Circular-4-p-6737.html), [pinned firmware README](https://github.com/respeaker/reSpeaker_Flex/blob/99a5047129c158beb655daf5f38b325ebef0974a/xmos_firmwares/README.md). Select the circular four-mic version **without XIAO**: another Wi-Fi/MCU is unnecessary for the Linux carrier. Geometry must match the firmware image. The November research did not execute firmware. The [8 December bench evidence](../../reports/bench/2026-12-08/) now covers USB circular/48kHz/two-channel v1.0.4 enumeration, capture, and creator-heard playback. It does not validate the proposed I2S connections, music bandwidth, AEC performance or physical privacy interposer.

## Proposed Flex privacy interposer

Seeed's published 24-contact FPC table identifies two MIC_VDD contacts (1/2), clock (4), eight potential data contacts (6/8/10/12/14/16/18/20), two GPIO contacts (22/23) and ground contacts. This is **research transcription only**, not a verified footprint or wiring order. Contact orientation, cable side, PCB revision, populated microphones and both connector schematics must be confirmed before the draft transcription can become an approved mating symbol/footprint. Isolate even unused data/GPIO contacts rather than silently passing them through.

The proposed independent boundary is:

- A maintained multipole privacy switch **physically interrupts both MIC_VDD feed contacts**, which must join only on the intended side of the boundary. No software-driven bypass power path.
- Three four-channel signal switches could isolate all eleven non-ground signal contacts (clock + eight data + two GPIO). TI **TMUX1574PWR**, TSSOP-16, is a candidate: its datasheet documents powered-off protection for signals up to 3.6V and an enable/disconnect control. Check exact logic polarity, leakage, edge rates, overshoot and loading before selection. It is not an isolation barrier against mains or a proof of privacy by itself.
- Their disconnect control is hard-wired to a dedicated physical switch pole, defaults to **isolated**, and is absent from writable host/XMOS nets. Design safe power sequencing so neither side is back-powered during boot/off. A GPIO can only observe a **unidirectionally buffered** status; configuring that GPIO as an output must have no effect on the switch or indicator.
- Another physical pole supplies a separate red LED through a resistor from a protected non-software-switchable rail. It is independent of the addressable ring, its data, night mode and XVF3800 GPIO. A preliminary 5V/2mA red-LED estimate is about 1.5kΩ for an assumed 2V LED, but final LED Vf, tolerance and visibility must be verified. Do not place this supply behind Linux's LED-power enable.
- Discharge the microphone-side rail, isolate/clamp idle data appropriately and use no pull-up to an active rail on the isolated side. Keep ground continuous. Account for microphone decoupling discharge and sequencing when specifying the cutoff transition time.
- Fit test points on both sides of the power boundary and the physical control. Confirm no alternate board, encoder board, service connector or XIAO adds a microphone/power path outside the boundary.

At 0.1µA hypothetical maximum leakage per signal, eleven paths sum to 1.1µA; a 47kΩ bleed would produce roughly 52mV. This is an **illustrative leakage bound**, not a component-value approval: use the actual datasheet limits at temperature, leakage from every device, capacitor discharge, microphone minimum operating voltage and scope measurements. Opening VDD alone while still clocking PDM can back-power a microphone through its input protection.

The physical indicator initially reports switch/cutoff-command position, **not an independently measured certification of every contact**. A welded contact, assembly error or failed isolator needs inspection/fault testing. The mechanical switch can also carry a visible OFF position. A stronger single-fault requirement would need independent rail monitoring/indicator logic and possibly redundant cut paths; that is not silently claimed here.

## Privacy release gates

1. Obtain exact Flex FPC electrical documentation or verify all 24 contacts and every array power path against the physical hardware with independent engineer review. Confirm the exact microphones and ratings. No inferred pinout may enter an approved schematic.
2. Review hardware truth table: LIVE, MUTED, unplugged cable, switch transition/bounce, boot, Linux crash, core reset, USB service power, rail loss and indicator failure. Ensure a disconnected control fails isolated and software cannot override it.
3. Measure microphone rail and every possible injection path at cutoff, including hostile host/XMOS GPIO configurations. Check all four raw microphone channels, not only the processed mute output. Distinguish old buffered samples from new acquisition.
4. Demonstrate full-quality playback and unchanged playback-reference clock/data with microphones electrically off. Demonstrate recovery and AEC reconvergence after unmute.
5. Record oscilloscope captures, board/firmware revisions and reviewer sign-off. Until then the design has a **privacy architecture proposal**, not a demonstrated privacy guarantee.

## Sense and level-buffer sourcing update — 25 November 2026

The working one-way privacy-status buffer is TI **SN74LVC1G17DBVT**, SOT-23-5 DBV, from the archived [SCES351Y October 2025 datasheet](../../references/datasheets/sn74lvc1g17.pdf). Inputs accept up to 5.5V; the Ioff table specifies up to ±10µA at VCC=0. Supply it from the relevant host 3V3 rail and add suitable contention/current limiting toward the observable GPIO. Its input must only observe the hardwired physical state; no writable host net may drive switch control or the red indicator. This is a component proposal, not a proved privacy boundary.

LCSC had215 DBVT sense-buffer parts in stock with MOQ/multiple5; the original DBVR listing was out of stock. The25November LED-buffer comparison was SN74AHCT125DR/SOIC-14, with4875 displayed parts, superseding an out-of-stock PWR listing. On26November the [working LED interface](LED_RING_SELECTION.md) moves to **TXU0101DCKR**, SC70-6, for its documented partial-power-down and supply-disconnect behavior. It requires a new footprint and explicitOE/rail-transition checks; the earlier AHCT part is not additive baseline. Live sourcing observations are dated in the cost ledgers and do not prove JLC assembly eligibility. The programmable ring remains separate from the independent physical privacy indication.

## Supplier reply integrated —27November2026

Seeed confirms MIC_VDD=systemVDDIO3.3V, reserved/unused array GPIOs, host-supplied BCLK/LRCLK for the exact48k slave binary and32-bit MSB-first slots. The schematic retains power/signal cutoff, isolates the unused GPIOs and now includes measurement points. The [detailed reply review](../sourcing/SEEED_REPLY_REVIEW_2026-11-27.md) records the supplied correspondence and English microphone datasheet limits. The reply's internal-MCLK statement is conditional, its framing/channel description is not a complete direction-specific configuration, and the stated FPC drawing has not yet been supplied. These holds and physical backfeed/reconnect tests remain; no new message was sent.
