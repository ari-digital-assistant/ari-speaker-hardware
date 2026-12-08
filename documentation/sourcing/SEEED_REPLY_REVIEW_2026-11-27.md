# Seeed reply review —27November2026

Source: [reply pasted by the creator](../../references/correspondence/seeed-flex-reply-2026-11-27.txt), signed Kasun / Seeed Technical Support. This is manufacturer correspondence as supplied by the creator; original email headers have not been supplied. The creator subsequently confirmed that Seeed sent no attachment despite mentioning a24-pin connector drawing. No additional message has been sent. The [original support submission](SEEED_FLEX_TECHNICAL_INQUIRY.md) remains preserved.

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

## Follow-up draft (not sent)

Thank you, Kasun. The 3.3 V supply and host-master confirmation are useful. For `respeaker_flex_i2s_c48k2ch_v1.0.4.bin`, could you confirm these remaining points?

1. Does that exact released binary operate at 48 kHz with host BCLK = 3.072 MHz and WS = 48 kHz, with no external MCLK? Please confirm the actual internal-MCLK configuration rather than the conditional case.
2. Is the wire protocol standard I2S with a one-BCLK delay after WS, or left-justified with no delay? What are the valid sample width/padding, clock edge and WS polarity?
3. Please give the channel sources separately for host→Flex SDIN left/right and Flex→host SDOUT left/right, including whether processed capture is on RX-right and what RX-left contains. Please also identify the revision-specific exposed pad names/numbers and logic levels.

4. Your reply mentions an attached 24-pin FPC connector drawing, but no attachment came through. Could you please send that drawing, including its revision and connector part number if available?

5. A separate question about the USB firmware, `respeaker_flex_usb_c48k2ch_v1.0.4.bin` (VERSION reads 1.0.4, BLD_MSG ua-io48-sqr). As shipped, `AUDIO_MGR_SYS_DELAY` reads 12, while the XVF3800 user guide (XM-014888-PC v3.2.1) gives -32 as the default. On our bench, after 60 s of white noise through the speaker, the AEC removed essentially no echo from microphone 0 at 12 (0.1 dB), against about 15 dB at -32. Is 12 intentional for this build, and is there a recommended value for the Flex? We also found that the guide's System Delay procedure (microphone on category 3, reference on category 5) gave a lag of 0 samples at 16 kHz with `AUDIO_MGR_SYS_DELAY` at both 12 and -20 in this firmware, so we compared microphone 0 before and after the AEC instead. Is that expected?

Point 5 was added on 8 December 2026. Its echo figures come from `reports/bench/2026-12-08/delay-ring-lifted-1-report.json` (12 then -32, 60 s of noise each, mic ring propped clear of the desk); the System Delay lags come from `delay-1-report.json` and `delay-2-report.json`. Earlier delay sweeps (`delay-sweep-1`) ran with the ring flat on the desk, which depressed every echo figure; there, 12 had measured about 5 dB worse than no AEC. The delay conclusion does not depend on them: the AEC filters peak 2.2 to 2.4 ms in with SYS_DELAY -32 (2 ms), so the echo reaches the mics about 0.2 to 0.4 ms after the undelayed reference, and +12 (0.75 ms of reference delay) would put it ahead of the reference. The creator approved adding it to this draft; sending still needs a separate go.

On 8 December 2026 the creator posted the point 5 delay finding publicly as [respeaker/reSpeaker_Flex#4](https://github.com/respeaker/reSpeaker_Flex/issues/4), citing the same problem on the XVF3800's 48 kHz USB builds (respeaker/reSpeaker_XVF3800_USB_4MIC_ARRAY#31). A documentation check the same day found the I2S framing (standard I2S, 32-bit) and the input channel use (left = AEC reference) already documented by XMOS, so the email draft is due a revision before sending.

No additional supplier message is authorized or sent by this draft.
