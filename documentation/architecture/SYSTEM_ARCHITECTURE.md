# Proposed system architecture

**Current all-around audio research:** see [compact omnidirectional screening](OMNIDIRECTIONAL_SCREENING.md). Driver count, radial geometry and crossover/amp remain to select; the older single-driver block diagram is functional research, not a frozen acoustic layout.

Date: 25 November 2026. Status: **CM5 component direction approved; detailed architecture remains proposed**. See [audio/privacy detail](AUDIO_AND_PRIVACY.md), [calculations](../calculations/POWER_AUDIO_ACOUSTICS.md), [risks](../review/RISK_REGISTER.md) and [source index](../../references/README.md).

## Feasibility conclusion

The overall platform is plausible. The original suggestions cannot yet be combined into a verified design: the stock circular ReSpeaker's host-controllable mute is insufficient evidence for physical privacy; a 16kHz playback path is inadequate for music; the supply must be sized from a verified operating envelope rather than treating the conservative continuous-load case as normal use; and the DMA105-4's thermal wattage rating does not establish its bass output capability.

The recommendation addresses these separately: CM5 carrier, with the archived official CM4IO retained as research and the official CM5IO revision 2 archive now obtained and its pinout review still required, direct 48kHz I2S digital amplifier, a split XVF3800 microphone system with physical isolation, and a compact wall-adapter/USB-C PD direction with final rating and input circuit under review. Confirm the exact Flex clock/interface and privacy circuits before schematic commitment. Retain acoustic selection as an explicit decision, not an incidental enclosure choice.

## Block diagram

```mermaid
flowchart LR
    PSU[Compact certified wall adapter - rating TBD] --> PD[USB-C PD negotiation / load gating - proposal]
    PD --> PROT[Input protection - topology and limits under review]
    PROT --> PWR[Soft power and sequencing]
    PWR --> AMP[Integrated TAS5805M PBTL + LC filter]
    PWR --> BUCK[8A-class 5V buck]
    BUCK --> CM[CM5 wireless 4GB / 32GB eMMC]
    BUCK --> FLEX[ReSpeaker Flex core]
    BUCK --> LED[Filtered LED rail + 5V data buffer]
    CM --> MIX[All sources: mono mix / EQ / volume / protection]
    MIX --> I2S[48kHz common-clock I2S]
    I2S --> AMP
    I2S -->|Same final samples / left channel| FLEX
    FLEX -->|Processed speech on I2S capture| CM
    AMP -->|Floating two-wire speaker output| DRV[Driver + tuned enclosure / PR]
    MIC[Four microphones / circular array] --> ISO[Custom FPC privacy interposer]
    ISO --> FLEX
    SWITCH[Physical privacy switch] --> ISO
    SWITCH --> RED[Independent red indicator]
    CM --- REC[Internal programming / recovery connection]
    CM --- UI[Encoder / buttons / UART / test points]
    LED --> RING[Dial RGB ring]
```

Audio arrows show functional flow; I2S has separate playback/capture data wires and shared clock wires. Privacy isolation is between microphones and Flex core, not in the playback/reference link. Power switching and rail details require a schematic.

## Compute Module comparison

Evidence: Raspberry Pi [CM4 product page](https://www.raspberrypi.com/products/compute-module-4/), [CM4 datasheet](../../references/datasheets/cm4.pdf), [CM5 product page](https://www.raspberrypi.com/products/compute-module-5/) and [CM5 datasheet](../../references/datasheets/cm5.pdf). Availability and lifecycle statements checked 25 November 2026; advertised UK prices recorded below; delivered cost and stock at purchase remain unverified.

| Topic | CM4 previous proposal | CM5 approved direction | Consequence |
| --- | --- | --- | --- |
| Exact configuration | CM4104032: wireless, 4GB, 32GB eMMC | CM5104032 / SC1595 listing: wireless, 4GB, 32GB eMMC | Verify order code against actual supplier before purchase |
| CPU | Four Cortex-A72 at 1.5GHz | Four Cortex-A76 at 2.4GHz | CM5 offers more compute headroom; no workload-specific performance factor measured |
| Network | 802.11ac, Bluetooth 5, Gigabit PHY | 802.11ac, Bluetooth 5, Gigabit PHY | Both support proposed network role |
| USB | One USB2 controller, hub for multiple host ports | USB2 plus two USB3 interfaces | USB3 unnecessary for the current audio/control use case |
| Lifecycle minimum | January 2034 | January 2036 | CM5 offers two extra published years; neither date means guaranteed stock |
| Power design reservation | 15W reserved for module; not a manufacturer maximum | Rebudget if selected; allow higher compute load and thermal headroom, do not compare unlike typical-load numbers | Existing datasheets' typical current figures are workload-dependent and not directly comparable |
| Reference material | Full official CM4IO KiCad schematic, PCB, libraries, Gerbers and models downloaded | Current CM5 documentation available; reference carrier would need separate adaptation | CM4 gives a practical, inspectable starting point |
| Carrier compatibility | CM4-specific design proposed | Pin/control/mechanical differences must be audited | Do not advertise a CM4/CM5 universal carrier without design work |

**CM5 wireless 4GB/32GB (CM5104032) component direction approved 25 November 2026.** The creator accepted the recommendation for extra processing headroom after comparing matching modules. No workload benchmark or thermal validation has been performed.

Decision evidence: CPC advertised [CM4 CM4104032](https://cpc.farnell.com/raspberry-pi/cm4104032/rpi-compute-module4-4gb-32gb-wifi/dp/SC15874) at £98.48 ex VAT and [CM5 CM5104032](https://cpc.farnell.com/raspberry-pi/cm5104032/cm5-4gb-32gb-wifibt-single/dp/SC21252) at £106.06 ex VAT, researched 25 November 2026. At 20% VAT these calculate to £118.18 and £127.27, respectively; the unrounded premium is £9.096 (about £9.10). These are advertised module prices excluding delivery, with backorder indications, not quotations or total-system cost estimates.

**Migration gate:** obtain/review the official CM5 carrier reference before schematic commitment. CM4-specific pins, socket/current assumptions, power allocations, recovery topology, clocking and RF geometry below are retained as earlier research, not verified CM5 design instructions. Recalculate supply and thermal requirements for CM5 and the final acoustic system.

## Official carrier starting point

The official [CM4IO KiCad archive](https://datasheets.raspberrypi.com/cm4io/CM4IO-KiCAD.zip) is retained at `references/reference-designs/cm4io.zip`; the original unpacked project is in `cm4io-upstream/`. Its files are named CM4IOv5 and the README says KiCad 6; the current product page says KiCad 8 or newer. Installed KiCad 10.0.8 can parse/export it. This is a version/documentation discrepancy to preserve, not a reason to edit the source archive.

The following CM4IO sections are earlier research inputs requiring CM5-specific review before reuse:

| Upstream sheet / feature | Proposed reuse | Required re-engineering |
| --- | --- | --- |
| CM4_GPIO / module symbol and footprint | Connector arrangement, rails, GPIO_VREF, activity and boot signals | Exact socket suffix/stack height, signal budget, sequencing and independent power domains |
| CM4_HighSpeed | USB pair and recovery, integrated GbE PHY magnetics interface | Port selection, ESD, connector placement, return paths and cable/shield termination |
| USB2-HUB | USB2514B family, crystal, straps, reset and USB topology | Downstream power limits, unused ports, exclusive recovery path, no VBUS backfeed |
| PSUs | Reference for enable/control concepts only | Protected input/converters must be reviewed for the selected USB-C PD contract; earlier19V/90W direction is historical |
| RTC / PCIe / HDMI / cameras / HAT / SD | Read for pin context | Omit unneeded features, do not blindly copy their pins/pull-ups or board area |

The reference has many ERC/DRC findings under current rules, fully retained in [the tooling report](../../reports/tooling/TOOLCHAIN.md). They are **not accepted exceptions for Ari**. Reused nets, symbols, footprints and layout must be checked against current manufacturer documents and current stack-up. In particular, the proposed Hirose socket's per-contact current and maximum reflow profile need qualification against CM4 load and the chosen assembler; the reference design's use of a socket does not approve a new current budget or process. See the connector gate in the power calculations.

## Carrier interfaces

The CM4-specific interface details in this section remain the previous proposal pending a complete CM5 pin/function/clock/recovery audit. No CM5 pin assignment is established by substitution.

- **I2S:** CM4 master for BCLK/LRCLK, Flex and TAS5805M slaves proposed. 48kHz × two 32-bit slots = 3.072MHz BCLK. Exact MCLK requirement, pad mapping, firmware channel routing and Linux multi-codec configuration are Stage 2 entry blockers. Use a short, ground-referenced connection to Flex; buffer/series termination follows measured edge behavior, not arbitrary long wiring.
- **I2C:** host control of amplifier and XVF3800 on a supported bus. Verify addresses/straps against the exact boards. Do not connect two actively driven codec-control masters together. Use dedicated open-drain reset/control isolation where power domains differ.
- **GPIO:** reserve PCM GPIO18–21 for audio and standard UART GPIO14/15 for debug, as documented in the CM4 datasheet. Reserve SPI for ring output if that driver path is chosen; no PWM/DMA contention with audio. Assign all other GPIO only after a pin-function/resource table is reviewed. The requirements do not yet constitute a connector pinout.
- **Ethernet:** omitted by creator decision on 25 November 2026; Wi-Fi-only networking, Bluetooth retained. No RJ45, magnetics or Ethernet-specific protection/routing in the carrier baseline. Check manufacturer instructions for unused module PHY pins and any supported power-saving configuration; do not infer a removable module-side PHY or power saving without evidence.
- **USB accessory host:** removed by creator decision on 25 November 2026. Omit the external socket, hub and dedicated host-port power switch unless a separately justified internal device requires them.
- **Flashing/recovery:** retain an internally accessible service connection. Verify the selected CM5 manufacturer recovery path, boot controls, signal routing and VBUS isolation. A hub or host/recovery mux is not a default requirement after removal of the external host. No pinout or service connector type is approved yet.
- **Debug/test:** labelled 3.3V UART, ground, main/5V/3V3 rails, PG/enable/fault, I2S clocks/data, privacy supply/enable/sense, amplifier outputs **marked floating**, and service-USB inspection points chosen without adding long high-speed stubs. No RS-232 voltages on GPIO.
- **Controls:** rotary A/B/push, assistant, software mute, recessed factory reset and power request. RC/input protection and software debounce; factory reset requires deliberate hold/confirmation behavior. Audio output starts muted while booting, shutting down or clocks/configuration are invalid.
- **Lighting:** provisional 24 individually addressable 5V RGB devices; exact revision/current and ring diameter not fixed. Use an AHCT-class buffer at 5V with TTL-compatible inputs, local ceramic decoupling, ring bulk capacitor, current-limited supply, and data held safe when LED rail is off. No GPIO powers LEDs directly. Hardware red privacy indication is outside this chain.

## PCB and mechanical direction

Start with a four-layer carrier: outer component/routing layers, a continuous ground reference close to high-speed routes, and a power/distribution layer with carefully controlled return paths. Do not split ground under service-USB/I2S. Put switching-current loops and output filters compactly near their ICs; isolate by placement and return-current control. If a four-layer arrangement cannot give both outer signal layers an adequate reference, use six layers instead of routing over discontinuities.

USB2 target 90Ω differential, with ideal intra-pair length difference below 0.15mm per CM4 §2.4; Ethernet routing is excluded from Ari; CM4IO Ethernet material is retained as upstream reference only. Fabricator-selected dielectric/copper thickness determines track width/gap; do not copy reference widths onto a different stack-up. Avoid routing unused PCIe/video nets. Use ENIG where justified for the 0.4mm module connector pitch; confirm assembly process and land pattern rather than using fabrication minimums as default design rules.

Prefer the official external antenna kit, away from the Class-D wiring, heatsink and driver magnet. The CM4 internal antenna alternative requires no metal/ground below it, minimum 6.5 × 11mm ground-plane cutout (ideally 8 × 15mm), and suggested 10mm nearby metal clearance per the datasheet. Include all boards, fasteners, fabric hardware and thermal metal in that review. Final RF performance needs measurement.

No Ari PCB outline, mounting pattern or acoustic enclosure geometry is frozen. Reference-board geometry is not the product envelope. A sealed acoustic volume, vibration-isolated microphone board, vented electronics volume, electrical clearances, passive-radiator travel and thermal spreader must be reconciled before detailed mechanical CAD.

## Software capability boundary

Hardware supports standard Linux audio/network/GPIO paths; it does not establish Spotify authorization/certification, Bluetooth profile behavior, multi-room synchronization, latency or API implementation. All network/Bluetooth/assistant sources must enter one final software render graph. Multi-room clocks may need rate correction in software before this graph. Prevent applications from opening an alternate physical audio route that bypasses the AEC reference. Basic operation must survive loss of WAN without relying on a mandatory vendor cloud.

Current CM5 power/control selection: [CM5 carrier update](CM5_POWER_AND_CONTROL.md). Native PWR_BUT is the working approach; the separate LTC2954 is no longer in the baseline. The updated no-USB-host allocation supersedes old CM4 power totals for current selection.

26November power update: [compact USB-C review](COMPACT_USB_C_POWER.md) supersedes the large90W brick recommendation. Existing19V passives/protection calculations are conditional research, not a validated USB-C input.

26November input detail: [USB-C input proposal](USB_C_INPUT_PROPOSAL.md). Default PD-controller attachment signaling must not energize full loads; valid20V contract plus detach-safe gating and independent voltage/fault checks are required. TPS259470ARPWR is a smaller protection comparison; previous19V external reverse-FET set is historical, not an additive USB-C BOM.

26November consolidation: [closeout review](../review/STAGE1_CLOSEOUT.md) is the current bounded architecture/cost/gate summary. Passive crossover, acoustic finishing and printed geometry are explicit BOM bundles; SC1752 is a passive-cooler candidate, not proof of fanless operation. Missing Flex revision/clock evidence still blocks interface commitment.

26November creator acceptance: Stage1 research is complete with the digital primary route, USB/Flex-headphone/analogue-power-amplifier fallback and a physically controlled microphone interposer. [Stage2 handoff](../review/STAGE2_HANDOFF.md) owns exact wiring/clock/gain/AEC/privacy/qualification checks; no manufacturer reply or physical test is inferred from acceptance.
