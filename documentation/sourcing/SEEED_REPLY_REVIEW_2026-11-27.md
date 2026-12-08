# Seeed reply review —27November2026

Source: [reply pasted by the creator](../../references/correspondence/seeed-flex-reply-2026-11-27.txt), signed Kasun / Seeed Technical Support. This is manufacturer correspondence as supplied by the creator; original email headers have not been supplied. The creator subsequently confirmed that Seeed sent no attachment despite mentioning a24-pin connector drawing. A follow-up email was sent on 8 December 2026 (see below). The [original support submission](SEEED_FLEX_TECHNICAL_INQUIRY.md) remains preserved.

## Firm statements and resulting design work

| Manufacturer statement | Disposition |
| --- | --- |
| Internal schematics are not open-sourced | Record this limitation; do not wait for a complete internal schematic. Obtain the omitted drawing, then qualify the interposer against it, the actual revision and independent physical inspection/tests |
| MIC_VDD is the system VDDIO3.3V supply | Update sheet08 and the privacy test plan to3.3V nominal. This rail comes from the Flex; do not connect a second3.3V regulator to it |
| Both array GPIO signals are currently unused/reserved | Keep both in the hardware isolation boundary. Present firmware usage does not justify a permanent backfeed path or a writable route around the switch |
| Clock/data/power/GPIO cross the FPC | Consistent with the existing public24-contact table. Does not independently prove contact orientation, internal pull-ups, every power path or mating footprint |
| Exact `respeaker_flex_i2s_c48k2ch_v1.0.4.bin` receives BCLK and LRCLK/WS | Confirms the CM5-host-master direction.48kHz ×2slots ×32bits gives3.072MHz BCLK as arithmetic, not a measured waveform |
|32-bit slots, MSB-first | Use this in the interface specification. Valid sample width, padding, WS-to-MSB delay and clock-edge timing still need a complete configuration/trace |
| IM69D130 microphone document provided | Retain the supplied Chinese PDF and the controlling English manufacturer datasheet; review power/timing/temperature limits below |
| AWM20624,80°C,60V,VW-1 cable marking | Record as the supplied cable specification. It does not identify an exact connector MPN, contact side or pin1 orientation and does not authorize60V operation of Ari electronics |

## Conditional or ambiguous statements retained as holds

**MCLK is not definitively resolved.** The response says an external clock should not be needed *if* this binary uses its internal-MCLK configuration. That does not establish that it does. Keep no-MCLK operation of this exact48k binary as a manufacturer-confirmation/bench gate. Do not add an unrelated oscillator or treat a16k example as a tested48k configuration.

**I2S and left-justified framing are different protocol settings.** The reply says “left-justified data alignment within each slot”. That can describe sample placement within a32-bit word without specifying whether the MSB follows WS immediately or one BCLK later. The published example calls `defaultConfig(RXTX_MODE)` without explicitly setting the framing mode and does not pin the AudioTools version. Do not select Linux `left_j` solely from this wording. Verify WS polarity, data edge, MSB delay, valid sample bits and padding against an exact configuration or logic-analyzer trace.

**Separate transmit and receive directions remain essential.** The reply identifies left/channel0 as playback AEC reference and right/channel1 as processed microphone audio. These have opposite directions in the intended full-duplex system. It does not completely specify both slots on each separate SDIN/SDOUT wire. The [retained firmware README](../../references/reference-designs/flex-firmware-readme.md) describes2ch as processed stereo output. Treat the reply as evidence for a left playback reference and a processed capture channel, not proof that one physical serial-data wire should be connected in both directions or that RX-left has a particular source.

Firmware identity already retained in the vendor tree: repository commit `99a5047129c158beb655daf5f38b325ebef0974a`; exact path `xmos_firmwares/i2s/v1.0.4/respeaker_flex_i2s_c48k2ch_v1.0.4.bin`; Git blob `befbdf9b69b1e41ded8c9d4536cbd3875f8388c6`,884736bytes. A Git blob ID is not a downloaded-file SHA256. No binary has been downloaded, flashed or executed.

The [published XIAO example](https://wiki.seeedstudio.com/respeaker_flex_xiao_i2s/) was reread and [archived](../../references/web/respeaker-flex-xiao-i2s-2026-11-27.html). It requests16kHz,2channels,32bits and host-master mode. It sets ESP32 GPIO8 BCLK,7 WS,44 TX and43 RX; those are **ESP32 GPIO numbers, not Ari/Flex connector pin numbers**. It has no explicit MCLK assignment. Its test accepts sufficiently many nonzero samples; this is not a music-bandwidth, exact-channel, AEC, privacy or48k qualification test. [Extracted code](../../references/web/respeaker-flex-xiao-i2s-2026-11-27.cpp) is retained for source review, not built or run.

The creator confirms that no attachment arrived with Seeed’s reply. The mentioned FPC drawing was omitted by the sender; it is not a file the creator has yet to forward. Neither its filename/revision nor connector part number is invented. Existing STEP/DXF resources were already retained; these are mechanical models, not disclosure of internal circuitry.

## Microphone source review

Controlling source: [Infineon English IM69D130 datasheet](../../references/datasheets/im69d130-en.pdf), Revision1.0,19December2017; [upstream](https://www.infineon.com/assets/row/public/documents/30/49/infineon-im69d130-datasheet-en.pdf), SHA256 `7d6c2bebd1da22cec7376747a6cad97b2d1548825e917f51ba3b73939bd8b541`. The [Chinese file supplied by Seeed](../../references/datasheets/im69d130-cn.pdf) is also retained with its original hash; it identifies the English version as controlling. Pages7/8 were rendered and visually inspected.

- Supply range1.62–3.6V supports the stated3.3V nominal rail. Any-pin4V is an absolute maximum, not a permissible normal signal level or a privacy threshold.
- Table3 lists a70°C ambient absolute limit when VDD>3.0V. Keep the microphone region below this with engineering margin; do not substitute the100°C line or the cable's80°C marking for the3.3V microphone limit.
- PDM clocks are0.4–3.3MHz in operating modes; at≥2.9MHz duty-cycle range is48–52%, with maximum rise/fall13ns. The public board table's generic2–4MHz description is not a blanket4MHz microphone approval.
- Table5 gives20/50ms **typical** startup to its sensitivity criteria after minimum VDD and clock are applied, under stated1.8V/25°C conditions. These are not guaranteed3.3V unmute deadlines or AEC-convergence times. Verify supply ramp, signal reconnection, discarded stale samples and AEC recovery physically.
- The1.3mA current maximum is under the table's1.8V test conditions. Do not claim4×1.3mA as the complete3.3V array worst-case current. Actual array bypasses, pull-ups, GPIO wiring and current still require qualification.

The [current Infineon part page](https://www.infineon.com/part/IM69D130) marks the standalone microphone not for new design. Ari purchases a Seeed module containing the microphone; this does not authorize replacing its microphones or changing the array calibration. Record lifecycle/revision risk and verify the supplied module revision when procuring prototypes.

## Follow-up email (sent 8 December 2026)

Revised 8 December 2026 after a documentation check. XMOS's XVF3800 guide already documents the I2S framing (standard I2S, one BCLK after WS, 32-bit samples) and the input channel use (left carries the AEC reference, right is ignored), and the outputs are configurable through `AUDIO_MGR_OP_L`/`AUDIO_MGR_OP_R`, so those questions were dropped. The `AUDIO_MGR_SYS_DELAY` finding went to Seeed's GitHub instead, as [respeaker/reSpeaker_Flex#4](https://github.com/respeaker/reSpeaker_Flex/issues/4), posted by the creator. The creator approved this four-question version for sending.

Thank you, Kasun. The 3.3 V supply confirmation is useful. A few points remain:

1. Clock direction for `respeaker_flex_i2s_c48k2ch_v1.0.4.bin`: your reply says the Flex receives BCLK and WS from the host, and the firmware README calls the I2S images slave images. However, a Seeed reply on GitHub (reSpeaker_Flex issue #1) says all Flex firmwares are set to I2S master by default. Which is correct for this binary? If the Flex is the slave, does it run at 48 kHz from host BCLK (3.072 MHz) and WS alone, with no MCLK input? We ask because issue #43 on the XVF3800 repository reports the slave firmware's internal PLL not locking to host clocks.
2. Could you identify the core board's exposed I2S pad names or numbers, and their logic levels, for the current revision?
3. Your reply mentions an attached 24-pin FPC connector drawing, but no attachment came through. Could you send it, with its revision and the connector part number? The wiki's pin table and board outlines don't include these.
4. The Flex v1.0.0 changelog mentions control parameter profiles (`usb_aitool_v1`, `usb_smarthome_v2` and others). Which one does the 48 kHz USB build use, and can we select a different one?

For your information, we have reported that the 48 kHz USB build ships `AUDIO_MGR_SYS_DELAY` = 12, which stops the AEC working, as issue #4 on the reSpeaker_Flex repository.

Sources checked for the revision: XMOS XM-014888-PC v3.2.1 datasheet sections 03 and 05 and user guide sections 02, 03 and the control command appendix; the Seeed reSpeaker Flex wiki (11 pages); `respeaker/reSpeaker_Flex` at its latest commit (`99a5047`, unchanged since the pinned copy) and its issue #1; `respeaker/reSpeaker_XVF3800_USB_4MIC_ARRAY` issues #31 and #43 and its I2S firmware changelog. Bench evidence for the delay is in `reports/bench/2026-12-08/delay-ring-lifted-1-report.json`.

The creator reported sending this email on 8 December 2026, as a reply to Kasun, from their own mailbox. The final wording (sign-off, and whether the closing line about issue #4 was kept) was the creator's choice and is not recorded here. Await Seeed's reply; record it beside the original reply.
