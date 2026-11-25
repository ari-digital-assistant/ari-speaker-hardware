# Preliminary power, audio and acoustic calculations

**Current calculations:** [CM5/no-host-USB power allocation](../architecture/CM5_POWER_AND_CONTROL.md) and [ND105-4 compact bass study](COMPACT_BASS_STUDY.md) supersede the older CM4/DMA105-4 selection inputs retained below. Neither is hardware validation.

**USB scope change — 25 November 2026:** external USB accessory host removed by creator approval. The 4.5W host reservation and hub allowance below are preserved historical inputs; revised CM5/final-audio supply sizing must omit removed loads and establish the actual service-interface overhead. Existing totals are not the current selected architecture budget.

**CM5 migration status — 25 November 2026:** CM5104032 wireless / 4GB / 32GB component direction is approved. CM4-specific interfaces, power/current allocations and tests retained below are earlier research requiring CM5 review. They do not establish CM5 pin compatibility, supply sizing or thermal performance.

Date: 25 November 2026. Reproduce with `/usr/bin/python3 scripts/engineering_calculations.py`. Inputs and results are saved in [the script](../../scripts/engineering_calculations.py), [JSON results](../../reports/calculations/engineering-results.json) and [bass sweep CSV](../../reports/calculations/bass-model.csv). These are arithmetic and a linear lumped acoustic model, **not SPICE, FEM, measured frequency response or validated component values**.

## 1. Conservative simultaneous power budget

| 5V-side load | Reserved power | Basis |
| --- | ---: | --- |
| CM4 | 15.0W | 3A engineering reservation; manufacturer typical operating current 1.4A is not a maximum |
| Flex core + microphones | 3.0W | Unmeasured allocation, to replace with manufacturer maximum/bench result; onboard output amp unused |
| External USB | 4.5W | Conservative 0.9A capacity; USB2 default entitlement is 0.5A unless a supported scheme advertises otherwise |
| Ring, provisional 24 devices | 7.2W | 24 × 60mA × 5V worst-case design envelope; not asserted as exact WS2812 revision current |
| Hub, 3V3 conversion, controls, privacy indicator and overhead | 2.0W | Allocation pending full BOM, measured hub/rail loads |
| Total | **31.7W / 6.34A at 5V** | Independent maximum reservations, no music crest-factor discount |

Use assumed **90% buck efficiency**, **88% amplifier efficiency**, and 0.5W input protection/soft-power overhead. These are intentionally estimates, not guaranteed datasheet minima. The amplifier efficiency needs dummy-load measurement; low output and idle efficiency differ.

`Pinput = 31.7/0.90 + Paudio/0.88 + 0.5`

| Audio electrical output | Input estimate | Current at 19V | Input × 1.20 |
| ---: | ---: | ---: | ---: |
| 20W | 58.45W | 3.08A | 70.14W |
| 25W | 64.13W | 3.38A | 76.96W |
| 30W | **69.81W** | **3.67A** | **83.78W** |

A 65W adapter is effectively at its limit at 25W and exceeded at 30W in this case. **Recommend 19V/90W**, e.g. MEAN WELL **GST90A19-P1M**, rated 19V/4.74A, subject to genuine supplier, current certificates, UK mains lead, connector and thermal derating checks. This is a candidate external certified supply, not a claim of whole-product certification. Manufacturer source: [GST90A datasheet](../../references/datasheets/meanwell-gst90a.pdf), output table and mechanical/plug drawings. Its stated 19V tolerance ±4% gives **18.24–19.76V**, before cable drop. Do not substitute a 24V supply casually: amplifier operating maximum is 26.4V and transients/OVP must be accounted for.

The power budget is an allocated worst-case scenario, not a guaranteed system maximum; there is no final circuit/BOM or measured maximum yet. For 90%/88% efficiency assumptions, the 90W adapter's nameplate headroom is about 20W at the 30W case. If efficiencies deteriorate to 85% buck / 80% amp, input rises to about 75.3W, still requiring final thermal/adapter derating and transient review.

## 2. Regulation, protection and shutdown

**Main 5V converter candidate:** TI **TPS56838RPAR**, 4.5–28V input, 8A rating, 3 × 3mm VQFN-HR-10. The downloaded [TPS5683x family datasheet](../../references/datasheets/tps56837.pdf) covers this variant. Forced continuous conduction avoids pulse-skipping modulation in the audio band, at the cost of light-load losses. TPS56836 out-of-audio mode is an alternative; TPS56837 Eco-mode is not an automatically equivalent acoustic choice. TI part pages prove these order codes exist, but dynamic inventory was not reliably established.

Reserve 6.34A operating load and 20% margin = **7.61A**. An 8A IC label does not prove an 8A enclosed PCB can dissipate the heat. Review minimum current limit, inductor peak/RMS current, copper, connector current, stability, input ramp and worst-case ambient before selection. If margin cannot be demonstrated, move to a higher-current design or separately regulate the LED branch and recalculate it.

**Module connector gate:** the 15W/3A CM4 figure above is a conservative power-supply allocation, not an approved continuous current through its socket. The [Hirose exact socket specification](https://www.hirose.com/en/product/p/CL0684-4033-4-51) lists **0.3A/contact**; CM4 has six +5V input contacts (77/79/81/83/85/87). Simple multiplication gives 1.8A before sharing/temperature derating, so a 3A module branch cannot be declared qualified with that rating. Obtain manufacturer/application guidance for the actual mated pair and measure boot/workload peaks; use an explicitly approved connector/current envelope. Do not assume a different carrier receptacle upgrades the module-side plug's limits. This does not reduce the total rail design reservation automatically or imply the actual CM4 workload consumes 15W.

The exact Hirose specification sheet also states a **250°C maximum soldering profile**, while the current JLC economic assembly page advertises **255±5°C** reflow. Confirm the exact part's permitted profile and a qualified assembly route, such as an appropriately controlled lower-temperature service or secondary connector operation, before treating it as assembly-ready. The page's standard-service profile differs. This is a sourcing/process gate, not an accepted temperature exceedance.

Propose roughly **5.05V nominal** at the module feed, with a complete ±2% steady-state error budget, then account for wiring and dynamic error. CM4 requires 4.75–5.25V **at its connector**; a 5.1V set point with loose tolerances can consume the upper margin. Example arithmetic only: for Vref=0.6V, a 10kΩ lower resistor gives an upper resistor near **74.17kΩ** for 5.05V (74.2kΩ is an E96 candidate). Datasheet reference accuracy over temperature, resistor tolerances, ripple, load drop and transient overshoot must be combined; no divider is approved yet.

At 19V→5V, 500kHz and an illustrative 4.7µH, ideal inductor ripple is **1.57A p-p**: `ΔI=(Vin−Vout)×(Vout/Vin)/(f×L)`. Peak at 6.34A load is roughly 7.12A before current-limit/tolerance/startup margins. Inductor saturation and thermal ratings must cover the converter's fault/current-limit regime, not just this operating number. A 6.34A output with 90% efficiency dissipates about **3.52W** in the converter system.

Input protection proposal: fuse/current-limited connector → upstream TVS/filter → **TPS26631PWPR-class adjustable OVP eFuse with external reverse-polarity MOSFET** → controlled power distribution. [TPS2663x datasheet](../../references/datasheets/tps2663.pdf) explicitly requires an external N-FET for reverse protection; the eFuse alone is not sufficient. TPS26631 adjustable cutoff is preferred over family variants that clamp at 35/39V, which would exceed downstream amp/buck operating limits. Package and final order suffix must be checked in the final BOM.

Propose an OVP cutoff around 22V, subject to tolerance/transient/SOA calculation, and set input current limit above the legitimate maximum transient but below connector/cable/fuse ratings. A 4–4.5A-class initial study is reasonable for a 4.74A adapter; no final set resistor is selected. Review any variant's pulse-current support so it cannot invalidate connector protection. **A generic 24V TVS does not clamp below 26.4V**. An upstream TVS may clamp above the amplifier's limit because the eFuse is rated higher, but downstream overshoot/turnoff must be bounded with actual waveforms or simulation. Choose voltage-rated bulk/ceramics (typically 35V bulk/50V input ceramics as a starting study), account for MLCC DC bias, inrush and LC ringing.

Separate LED and amplifier current paths from logic/microphone supply feeds by placement, filtering and decoupling while retaining continuous ground. Do not feed an external 3V3 rail into a CM4-generated 3V3 output. Use buffers/isolation or switched pull-ups to prevent an always-on peripheral driving CM4 pins while its rails are off. GPIO_VREF comes from the appropriate module rail. Sequence amp PDN low until rails, clocks and configuration are valid; disable outputs before removing its supply per TAS5805M §7.6. Coordinate Flex I2C/I2S paths across power domains.

**Capacitance examples, not selected values:**

- A 2A load step lasting 100µs with 0.1V allowable droop needs **2,000µF** if a capacitor alone supports it (`C=IΔt/ΔV`); ESR adds immediate droop. A fast regulator response reduces this requirement. Select/measure transient response instead of simply fitting 2,000µF and declaring brownout solved.
- A 1.8A amplifier demand change for 1ms with 1V rail sag allowance needs about **1,800µF**, before ESR/cable/adapter response. Check inrush, eFuse SOA and filter resonance with whatever bulk is finally used.
- Powering a 15W shutdown load for 20s from 19V down to 12V at 90% conversion needs about **3.07F** (`0.5C(Vhi²−Vlo²)=P t/η`). Ordinary bulk capacitors cannot supply a graceful Linux shutdown after unplugging.

**Normal shutdown proposal:** rear momentary switch → hardware controller such as **LTC2954-1** → power enable, shutdown interrupt and host KILL acknowledgement. [Manufacturer datasheet](https://www.analog.com/en/products/ltc2954.html) documents pushbutton/interrupt support and 2.7–26.4V operation. Its supply must be protected even in standby; a sequenced split between protected always-on input and switched load branch is still to design. Linux stops new audio/writes, mutes amplifier, syncs/unmounts, then asserts power-off acknowledgement. The controller removes load rails. Define a deliberate long-hold forced-off path for a hung OS. Ordinary GPIO inactivity is not proof that Linux has shut down. Agree rear switch semantics before choosing its exact part and timer values.

An unexpected outage remains a hard power loss unless a separately engineered UPS is approved. Prefer a read-only/overlay root filesystem and power-loss-aware data policy in the later software project; neither makes incomplete eMMC writes physically impossible.

## 3. Amplifier capability, gain and floating wiring

Candidate [TAS5805M datasheet](../../references/datasheets/tas5805m.pdf), Rev D: 4.5–26.4V PVDD, I2S input with no MCLK required, 32/44.1/48/88.2/96kHz input, and mono PBTL. Manufacturer gives **33.6W at 18V/4Ω/1kHz/1% THD+N in BD PBTL**, and a headline 45W at 21V/4Ω/1%. Neither is a 19V low-distortion, full-band enclosure result.

The ideal lossless BTL sine bound at 19V/4Ω is **45.13W** (`V²/(2R)`), not a usable rating. Headroom, output resistance, real impedance, filter losses, supply sag and thermal limits reduce it. A **~25W nominal electrical ceiling** is a sensible initial test target, with measured clipping/THD and frequency-dependent speaker protection. A 4Ω speaker is not a constant 4Ω resistor: DMA105-4 Re=3.4Ω and its complex impedance varies with frequency/enclosure.

At nominal 25W/4Ω: **10Vrms, 14.14Vpeak, 2.50Arms, 3.54Apeak**. TI §7.3.8.1 defines 0dBFS as 29.5Vpeak at the default analogue gain; reduce gain rather than assuming digital full scale is safe on 19V. An illustrative −6.5dB analogue setting gives **13.96Vpeak / 24.35W nominal 4Ω** for a full-scale sine before other gains. At a purely resistive 3.4Ω this would be about 28.7W. It is a gain-staging example, not an independent hardware power limiter or an approved configuration. Positive DSP gain changes the result. Keep startup muted and cap user volume below measured clipping/excursion limits.

At 25W and assumed 88% efficiency, amplifier heat is **3.41W** (30W → 4.09W). TI reports RθJA 29.1°C/W on its specified four-layer JEDEC board and ~24°C/W on one EVM setup; multiplying 3.41W × 24 gives **82°C rise as an illustration of risk**, not a prediction for Ari. Copper/vias/airflow/ambient dominate. Use the exposed pad exactly as prescribed and measure thermals.

**Speaker wiring:** both terminals are actively driven. Neither may connect to ground, a grounded oscilloscope clip, shield or another amplifier channel. Use differential measurement or an appropriate differential probe. PBTL connections, register setting and pre/post-filter paralleling must follow TI's exact figure; never parallel arbitrary amplifier outputs. Add an LC output filter for speaker leads/nearby microphones/RF. TI §8.1.2/8.1.4 table gives minimum inductance as a function of PVDD, switching frequency and modulation (e.g. >12V at 384kHz: 10µH+0.68µF BD or 15µH+0.68µF hybrid minimum study values). At higher Fsw the documented scaling applies. Select saturation current for startup and clipping as well as music peaks; check effective inductance under bias, DCR, filter damping and load response. No final filter values or footprint are selected.

Alternative analogue path: **PCM5102APWR + TPA3118D2DAP(R)** would provide a documented DAC/analogue amp separation, but adds analogue routing, gain/noise work and parts; verify complete order codes before adoption. The digital TAS5805M avoids the DAC stage and has documented DSP/monitor features. Its proprietary tuning GUI access and Linux configuration blob/flow remain an integration risk; upstream driver presence alone does not settle these. Do not turn on dynamic amp processing after the AEC reference fork without retesting cancellation.

## 4. DMA105-4 and passive radiator study

Authoritative inputs: [DMA105-4](../../references/datasheets/dma105-4.pdf) and [DMA105-PR](../../references/datasheets/dma105-pr.pdf) manufacturer sheets. Values are nominal and need measurement on samples.

| Parameter | DMA105-4 driver | DMA105-PR |
| --- | ---: | ---: |
| Nominal impedance / Re | 4Ω / 3.4Ω | Not an electrical load |
| Fs | 72.7Hz | 37.9Hz unloaded |
| Qts / Qms | 0.51 / 2.6 | Qms 7.8 |
| Mms | 4.5g | 29.3g |
| Cms | 1.06mm/N | 0.60mm/N |
| Sd | 54.1cm² | 54.1cm² |
| Xmax, one-way | **2.5mm** | **9mm** |
| Linear swept volume, Sd×Xmax | **13.525cm³** | **48.69cm³** |
| Vas | 0.15ft³ ≈ 4.248L | 2.5L |
| Thermal/RMS rating | 35W manufacturer value | Not applicable |

One matching PR has 3.6× driver linear swept volume; two have 7.2×. This is useful capacity margin but does not prove maximum excursion is safe. The actual radiator motion depends on box, mass, damping and frequency, especially below tuning. Two opposed PRs may reduce enclosure reaction force if symmetric and matched; they add volume/cost and need different mass tuning.

The catalogue sensitivity 89.8dB at 2.83V/1m is about **86.8dB at nominal 1W/1m for 4Ω**, not 89.8dB/W. The listed 70Hz–20kHz range is not a flat in-box response or an SPL guarantee. The manufacturer's multiple-angle graph shows frequency/directivity variation; enclosure, fabric, dial obstruction and EQ alter it. A 4-inch driver's high-frequency directivity is a limitation for even room music coverage.

A simple sealed 3L estimate gives `Qtc=Qts sqrt(1+Vas/Vb)=0.793` and `Fc≈113Hz`. This is compact but does not produce deep bass without EQ/extra excursion. A PR can extend low-frequency output at moderate levels. Net air volume excludes driver, radiator hardware, braces, insulation displacement and electronics; gross product volume will be larger.

### Passive radiator tuning calculation

For N identical PRs, box acoustic compliance `Cab=Vb/(ρc²)`, and each PR's compliance Cmp and area Sp:

`Mtotal_each = [1/Cmp + N×Sp²/Cab] / (2πFb)²`

Using ρ=1.20kg/m³ and c=343m/s:

| Net box | PR count | Proposed tuning | Total moving mass / PR | Added mass / PR |
| ---: | ---: | ---: | ---: | ---: |
| 2L | 1 | 55Hz | 31.26g | 1.96g |
| 3L | 1 | 50Hz | 30.84g | 1.54g |
| 3L | 2 | 55Hz | 37.02g | 7.72g |
| 4L | 2 | 50Hz | 37.82g | 8.52g |

These calculate the PR/box resonance with driver held fixed, not the full coupled system's response peaks or final impedance minima. Include actual nut/washer/adhesive mass; do not confuse added mass with total moving mass. Suspension tolerances, moving air mass changes, leakage and fill alter tuning. Verify by impedance sweep and nearfield measurements before sealing the enclosure.

### Excursion and response model

The script combines driver electrical impedance `Ze=Re+jωLe`, mechanical impedance `Zm=Rms+j(ωMms−1/(ωCms))`, box compliance/leakage, PR mechanical impedances and back EMF. Driver velocity is `(Bl×V/Ze)/(Zm+Bl²/Ze+Sd²×Zbox)`. RMS phasors are converted to **one-way peak displacement** using √2/ω. A constant leakage resistance giving Q=10 at 60Hz is assumed. The CSV includes illustrative half-space coherent 1m pressure from driver and PR volume velocity. This lacks baffle diffraction, driver breakup/directivity, radiator separation, radiation impedance, thermal compression and nonlinear suspension/motor behavior; **do not present its SPL columns as predicted final product response**.

Input is 10Vrms (nominal 25W into a 4Ω resistor), swept 20–500Hz, with optional fourth-order Butterworth high-pass magnitude. Electrical input power actually varies with driver impedance.

| Box / PR | Max driver peak, unfiltered | Max driver peak, 60Hz HPF | Max PR peak, unfiltered |
| --- | ---: | ---: | ---: |
| 2L, 1 PR, 55Hz | 10.26mm | **4.19mm** at ~108Hz | 11.79mm |
| 3L, 1 PR, 50Hz | 10.17mm | **4.94mm** at ~91Hz | 12.15mm |
| 3L, 2 PR, 55Hz | 11.47mm | **4.74mm** at ~97Hz | 7.29mm |
| 4L, 2 PR, 50Hz | 11.48mm | **5.27mm** at ~87Hz | 7.82mm |

Even after the 60Hz HPF, every case exceeds the driver's 2.5mm limit at 10Vrms. The 2L example reaches its nominal Xmax at only about **5.97Vrms** for the worst frequency in this sweep, equivalent to 8.9W into a nominal 4Ω resistor. That is a screening result, not a measured safe rating; component tolerances and thermal/nonlinear limits can require more derating. A high-pass alone is insufficient: use frequency-dependent protection/dynamic bass reduction and lower maximum bass level, or choose a driver with more swept volume.

**Conclusion:** keep DMA105-4 as an affordable full-range evaluation option, but do not freeze it for Echo/Nest-class loudness/bass. Reserving 25W amplifier capacity is compatible with frequency-dependent limiting; it does not make 25W continuous bass acceptable.

### Alternatives screened

| Alternative | Manufacturer facts | Engineering implication |
| --- | --- | --- |
| Dayton ND105-4 | 4Ω, 4mm Xmax, Sd 51.5cm², Vd 20.6cm³, 30W, listed 60Hz–10kHz | More displacement than DMA105, lower sensitivity and limited treble; investigate tweeter/crossover, not a guaranteed direct upgrade |
| Dayton ND140-4 | 4Ω, 4mm Xmax, Sd 86.6cm², Vd 34.6cm³, 40W, listed 54Hz–8kHz | ~2.56× DMA105 swept volume, larger frame/chamber, tweeter/crossover needed. Manufacturer product page and PDF disagree on Bl (3.9 vs 4.42Tm); resolve/measure before modelling |
| Dayton ND20FA-6 tweeter | 6Ω, 15W, listed 3.5–25kHz, Fs ~2kHz | Candidate with a suitable measured crossover; do not operate full range or choose crossover solely from range headline |
| Sealed single full-range | No PR, easier airtight prototype | Bass extension/output limited; useful control enclosure |
| Port instead of PR | Can reduce parts cost | Required duct length, velocity/chuffing and bends may conflict with compact enclosure; model after volume/output choice |

Manufacturer ND105/ND140/ND20FA sheets are archived in `references/datasheets/`. A two-way option would require a passive crossover (including actual load presented to PBTL amp) or additional amplifier channels. TAS5805M stereo BTL is not automatically a 25W/4Ω woofer solution: review TI load/current requirements and recalculate total power. Acoustic choice is a major pre-schematic decision.

## 5. Thermal, grounding and measurement limits

Full-load electronics can dissipate roughly **27W** within/near the electronics chamber after subtracting the external USB reservation and ring branch, plus **7.2W** at the ring and most loudspeaker electrical power as heat in the acoustic chamber. This is an upper allocation case, not measured typical listening power. A PETG box is not a heatsink. Prefer an isolated metal spreader/heatsink in a vented electronics chamber; keep metal out of the antenna region and air leaks out of the acoustic chamber. Review connector/cable heating and plastic creep using the actual filament's specification.

Use one continuous ground system with controlled high-current loops, not arbitrary analog/digital splits. Keep buck switching node and amplifier PWM/filter loops short, ground-referenced I2S away from them, ring current returns out of microphone paths, and speaker wires twisted/short. Evaluate LC filter emissions, PSU common-mode noise and service-USB shield bonding (carrier Ethernet omitted by creator decision). Differential/ground-loop problems need measurement; a layout heuristic is not proof.

Nothing here establishes flat frequency response, bass cutoff, achieved SPL, THD, AEC suppression, wake accuracy, fanless thermal operation, regulatory compliance or electrical safety. The [validation plan](../testing/VALIDATION_PLAN.md) defines the evidence still required.

## Compact driver screening update — 25 November 2026

Research only; no exact pair, enclosure, amplifier or purchase approved. A candidate is ND105-4 plus ND20FA-6. Manufacturer sources: [ND105-4](https://www.daytonaudio.com/product/55/nd105-4-4-aluminum-cone-midbass-driver-4-ohm) and [ND20FA-6](https://www.daytonaudio.com/product/60/nd20fa-6-3-4-neodymium-dome-tweeter-6-ohm); the previously archived sheets remain the mechanical/electrical evidence. ND105-4 is 105mm across and 67mm deep, with 20.6cm³ linear swept volume versus the earlier DMA105-4 value 13.525cm³ (about 1.52 times, not a measured bass/SPL gain). A suitable crossover and measured off-axis response are still required; do not freeze the pair from nominal frequency ranges.

SoundImports [ND105-4 listing](https://www.soundimports.eu/en/dayton-audio-nd105-4.html), accessed 25 November 2026, advertises €36.45 (also €30.12 ex displayed tax), out of stock with 10+ expected 11 December 2026. The [ND20FA-6 listing](https://www.soundimports.eu/en/dayton-audio-nd20fa-6.html) search snapshot advertises €14.95 (also €12.36 ex displayed tax); live price/stock and UK destination treatment need checking. Those displayed prices total €51.40 for the two drivers only; they exclude unverified UK delivery/tax treatment and all crossover, radiator, amplifier and enclosure costs. They are not a UK delivered quotation or a total-system estimate.

A proposed screening envelope to discuss with the creator is at most approximately 200mm high × 150mm wide × 150mm deep (4.5L external rectangular bounding volume). The creator accepted this preferred maximum on 25 November 2026 with “Try not to exceed those dimensions”; aim smaller. It is not an established fit, acoustic volume or frozen PCB/enclosure geometry. Wall thickness, rounded shape, electronics/cooling/controls, mic clearance, driver intrusion and any radiator travel reduce available acoustic volume. Actual placement and acoustic modelling must establish whether the candidate fits and performs within that limit; do not enlarge the enclosure without discussing the trade-off.

## Omnidirectional preference — 25 November 2026

The creator prefers omnidirectional listening coverage. Reassess the simple front-facing ND105-4 + ND20FA-6 candidate; do not treat that pair or the €51.40 screening subtotal as an accepted all-around design. Two-way approval is a bass/treble division direction, not approval of extra tweeters, channels or expenditure. Compare a radial waveguide/diffuser approach against distributed treble drivers, within the preferred 200H × 150W × 150D mm maximum and sourced cost constraints. No candidate has passed placement, interference/directivity, crossover, enclosure or thermal validation.

Manufacturer examples establish possible approaches, not Ari feasibility: Apple documents a [custom 360-degree waveguide in the original HomePod mini](https://www.apple.com/newsroom/2020/10/apple-introduces-homepod-mini-a-powerful-smart-speaker-with-amazing-sound/) and [five horn-loaded tweeters in HomePod (second generation)](https://www.apple.com/homepod-2nd-generation/specs/), checked 25 November 2026. Do not infer their performance from generic drivers or copy their geometry without engineering evidence. Test horizontal polar response at multiple frequencies and loudness levels; an omnidirectional microphone array does not establish loudspeaker dispersion.
