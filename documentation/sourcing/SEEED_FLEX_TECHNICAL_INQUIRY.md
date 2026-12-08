# Technical inquiry to Seeed — submitted

Prepared and submitted 25 November 2026, following the creator’s explicit approval “yes fine”. Submitted through Seeed’s official Contact Us form, category Technical Support, using the project-configured name Keith Vassallo and reply address keith@vassallo.cloud. Country: United Kingdom; optional phone/order fields left blank. No files were attached. The form redirected to the support service and displayed “Thank you! Your form was successfully submitted.” Confirmation recorded at 22:40 UTC (Europe/London); no ticket number was displayed. This confirms website submission, not a technical reply or guaranteed email delivery. See the submission record in reports/sourcing/seeed-flex-inquiry-submission.json.

Subject: Hardware and 48kHz I2S integration details for reSpeaker Flex Circular-4, SKU 100005504

Hello,

I am evaluating the reSpeaker Flex Circular-4 without XIAO (SKU 100005504) for a Raspberry Pi Compute Module 5 carrier. The intended audio link is full-duplex 48kHz I2S, with the same full-band mono music stream sent to a separate amplifier and the XVF3800 playback/AEC reference. A separate physical switch must isolate the microphone array electrically while music continues.

Please could you provide or point me to the following manufacturer information for the current hardware revision?

1. Core-board and Circular-4 schematics, revision identifiers and connector drawings, including the exact 24-contact FPC connector/cable part numbers, mating contact orientation, cable-end thickness and pin-1 markings at both ends. The public pitch/pin-count table is not enough to verify a mating footprint and cable order.
2. The complete microphone-side power and signal boundary: MIC_VDD voltage/current, microphone MPNs, all populated data/clock/GPIO functions and any additional power/backfeed paths across the FPC. We intend to disconnect MIC_VDD and isolate every non-ground signal using a physical switch, independently of host software and XMOS firmware.
3. For `respeaker_flex_i2s_c48k2ch_v1.0.4.bin`, which of BCLK, LRCLK and MCLK are inputs and outputs at the module pads? Does this image require an external MCLK; if so, what exact frequency/ratio, electrical levels and relationship to BCLK/LRCLK are required? Is MCLK generated internally or available as an output in any supported 48kHz full-duplex configuration?
4. Supported I2S framing, slot width, channel selection and processed-capture routing for that image. Does the playback/AEC reference use only the left input/channel 0 in this profile? Please identify a manufacturer-tested host configuration or reference wiring at 48kHz if one is available. The public XIAO test is documented at 16kHz, and older Wiki firmware names differ from the current repository.
5. After an electrically isolated microphone array is reconnected while the core remains powered, is any reset/reinitialization or command sequence needed, and are any microphone clock/data sequencing restrictions specified?

We are not asking for bare-XMOS firmware or a custom processor implementation, and will not finalize carrier wiring from assumed pin assignments. Links to existing revision-specific drawings and integration guidance would be ideal.

Thank you.

## Reply supplied27November2026

The creator pasted a reply signed Kasun, Seeed Technical Support. See the [reply review](SEEED_REPLY_REVIEW_2026-11-27.md) and preserved text for confirmed details, conditional clock/framing statements and the FPC attachment still to obtain. The creator sent a four-question follow-up on 8 December 2026; see the reply review.
