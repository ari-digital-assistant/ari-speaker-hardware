#!/usr/bin/env python3
"""Build a portable, self-contained handover from the repository and observed bench data."""
from pathlib import Path
import csv
import hashlib
import html
import io
import json
import re
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
DOWNLOADS = Path('/Users/keith/Downloads')
NAME = 'Ari-Speaker-Handover-2026-12-08'
esc = html.escape
sections = []

def section(key, title, body):
    sections.append((key, title, body))

section('start', '1 Purpose and current position', r'''
<p>This handover is for Keith and the next assistant or electronics engineer continuing Ari Speaker. It captures the state on <strong>8 December 2026, Europe/London</strong>, including the latest bench feedback. It brings together the intended device, the actual hardware on the table, the editable design, access instructions, test evidence, software intentions, unresolved questions and next actions. It is deliberately detailed enough to continue without the chat.</p>
<p><strong>The project is a personal prototype for Keith, with schematics intended to be open source so others can build their own.</strong> It is not a commercial product development programme. Keith is an experienced software developer and Linux user with limited electronics and PCB design experience. Work should aim at one affordable, working, buildable unit. Independent professional electronics review is still required before manufacture.</p>
<p>Stage 1 research is complete and creator accepted. Stage 2 schematic work is authorized and incomplete. A 13-sheet editable KiCad draft exists, with 190 physical component references and 874 reviewed physical pin dispositions. There is no routed Ari PCB, manufacturing release or completed enclosure. The purchased official CM5 development hardware is a separate bench platform used to check the audio module before designing and manufacturing the custom carrier.</p>
<p>The CM5 boots and is reachable by SSH over Wi-Fi. The Flex was flashed successfully to circular-array USB 48 kHz two-channel firmware. USB playback and capture work, and Keith heard both a test tone and his own recorded voice. After several gain adjustments he described a simple replay as “adequate”. A subsequent simultaneous playback and speech recording test was unclear to him. <strong>That latest result leaves double-talk intelligibility and acoustic echo cancellation unresolved.</strong> Successful USB transfers and low residual level in one channel do not establish usable echo cancellation.</p>
<p>This document contains an explanatory handover followed by complete embedded copies of the current engineering documentation, BOMs, pin map, firmware metadata and relevant machine reports. The companion project snapshot contains the actual editable files, existing schematic PDF and netlist, scripts, retained manufacturer references and historic reports. The snapshot excludes Git internals, chat attachments and private voice recordings.</p>
''')

section('evidence', '2 How to interpret the evidence', r'''
<table><thead><tr><th>Label</th><th>Meaning in this handover</th></tr></thead><tbody>
<tr><td>Creator decision</td><td>Keith explicitly accepted a behavior, constraint or component direction. It does not automatically approve every circuit, a price or manufacture.</td></tr>
<tr><td>Manufacturer statement</td><td>A retained datasheet, reference design, firmware repository or Seeed support reply states it. Match the exact part, hardware and firmware revision.</td></tr>
<tr><td>Calculation</td><td>Reproducible arithmetic or a bounded linear model. It is not a scope measurement, SPICE validation or finished acoustic response.</td></tr>
<tr><td>Observed command result</td><td>A command actually ran and its output was inspected or retained. For example, ALSA enumerates two 48 kHz channels.</td></tr>
<tr><td>Creator listening report</td><td>Keith physically heard something and reported it. No calibrated sound level or independent intelligibility measurement is implied.</td></tr>
<tr><td>Proposal or TBD</td><td>An engineering direction or unresolved value. It must not be turned into an ordered part or verified connection by inference.</td></tr>
</tbody></table>
<p>The newest source takes precedence when its scope matches. November files saying “no physical tests performed” describe their historical state or the custom design, not the purchased module tests performed on 8 December. Older CM4, 19 V barrel-input, large-brick and front-facing acoustic studies remain for provenance; they are not additive requirements for the current proposal. The full appendices preserve their dates and wording, including superseded statements.</p>
<p>The live handover probe was read-only. It inspected OS identity, ALSA state, firmware checksum, service names and file metadata. It did not install anything, change firmware, alter gain, play audio or test AI services. The latest schematic ERC record remains the retained November run; the handover did not rerun or improve it.</p>
''')

section('intent', '3 Intended speaker and accepted constraints', r'''
<p>Ari already has Android and desktop implementations according to the original brief. This project adds a dedicated Linux smart speaker: wake word or button activation, room voice capture, speech recognition, assistant responses, speech synthesis, music, radio, Spotify Connect, Bluetooth reception, multi-room audio, browser configuration, REST and WebSocket access, Ari ecosystem integration and possible Home Assistant integration. These are intended capabilities. They are not all installed or working on this bench Pi.</p>
<table><thead><tr><th>Topic</th><th>Current accepted direction</th><th>Still to establish</th></tr></thead><tbody>
<tr><td>Compute</td><td>CM5 wireless, 4 GB RAM, 32 GB eMMC, CM5104032 direction approved</td><td>Exact workloads, enclosed cooling and custom carrier operation</td></tr>
<tr><td>Microphones</td><td>Seeed Flex Circular-4 without XIAO, SKU 100005504</td><td>Final digital interface and genuine hardware privacy cutoff</td></tr>
<tr><td>Audio</td><td>Mono from one speaker; compact two-way direction conditionally accepted; music is a primary requirement</td><td>Exact drivers, crossover, amplifier, measured response and output</td></tr>
<tr><td>Coverage</td><td>Prefer broad 360 degree horizontal sound coverage and all-around microphone capture</td><td>Actual acoustic guide, placement and polar response</td></tr>
<tr><td>Size</td><td>Prefer no more than 200 mm high by 150 mm wide by 150 mm deep; aim smaller</td><td>Fitting usable net acoustic volume, electronics and cooling</td></tr>
<tr><td>Network</td><td>Wi-Fi only; Bluetooth retained; omit Ethernet in the final device</td><td>RF placement and final configuration behavior</td></tr>
<tr><td>USB</td><td>No external everyday accessory host port; retain internal recovery and service access</td><td>Final connector and recovery wiring</td></tr>
<tr><td>Power</td><td>One external certified wall adapter, no internal mains; compact cable and wall supply preferred</td><td>Final USB-C contract, protection, wattage and operating envelope</td></tr>
<tr><td>Shutdown</td><td>Normal rear press turns on or requests clean shutdown; long hold forces off; restart after outage</td><td>OS, EEPROM and actual power-domain behavior</td></tr>
<tr><td>Backup</td><td>No battery backup in first revision</td><td>No automatic safe shutdown during mains failure is claimed</td></tr>
<tr><td>Cooling</td><td>Discreet rear or underside vents; sealed acoustic chamber separate from electronics; aim fanless</td><td>Thermal measurements inside the final enclosure</td></tr>
<tr><td>Bass</td><td>Retain fuller bass at ordinary levels; gradually reduce deep bass near maximum volume</td><td>Measured filter curves, thresholds and excursion protection</td></tr>
<tr><td>Budget process</td><td>Select a coherent set of parts, show the complete cost, then adjust with Keith</td><td>No complete current cost or new hard spending ceiling is established</td></tr>
</tbody></table>
<p>The original brief suggested CM4, a DMA105-4 full-range driver, Ethernet and an external USB host. Later explicit decisions supersede those suggestions. The original approximately £250 indication was an aspiration, not authority to invent a different total. An earlier £647 figure was withdrawn because its allowances were not adequately sourced.</p>
''')

section('purchased', '4 Purchased and available bench hardware', r'''
<p>The following inventory is based on Keith's purchase statements, photographs, assembly discussion and working enumeration. Receipts and exact prices have not been supplied. “Present” is not a claim that every label or included accessory MPN has been independently inspected.</p>
<table><thead><tr><th>Item</th><th>Present information</th><th>Role and limitations</th></tr></thead><tbody>
<tr><td>CM5 development kit</td><td>Official kit with CM5 supplied separately, IO board in metal IO case, cooling parts, antenna and power arrangement; the earlier kit selection was SC1595 with wireless 4 GB and 32 GB CM5</td><td>Bench computer and USB host. The live probe confirms the operating computer, not a reread of the module's physical label.</td></tr>
<tr><td>Compute Module</td><td>CM5104032 working selection; installed on the IO board and booting from eMMC</td><td>Expected reusable final compute module; exact final carrier still being designed.</td></tr>
<tr><td>Cooling and IO case</td><td>Kit cooler discussed and case fan wiring visible in the photo; assembled system boots</td><td>Do not confuse the bench kit cooling with the unpurchased SC1752 passive candidate.</td></tr>
<tr><td>External antenna</td><td>Rod antenna visible on assembled case; boot config has dtparam=ant2</td><td>Bench Wi-Fi. Final antenna arrangement must fit RF and mechanical constraints.</td></tr>
<tr><td>Flex Circular-4</td><td>Seeed reSpeaker Flex XVF3800, without XIAO, SKU 100005504 direction; separate core and circular microphone board with supplied ribbon</td><td>USB sound device, microphone processor, DAC and onboard small amplifier. Current product string C48K2Ch.</td></tr>
<tr><td>12 V 2 A DC supply</td><td>Barrel plug, nominal 5.5 mm outside and 2.1 mm center size as purchased discussion; exact make, model and measured voltage TBD</td><td>External bench supply for Flex amplifier. It is not the proposed final USB-C supply.</td></tr>
<tr><td>Female DC barrel adapter</td><td>Barrel socket to two screw terminals</td><td>Connects 12 V supply to red and black power leads. Polarity markings need to be followed, not color alone.</td></tr>
<tr><td>Temporary speaker</td><td>4 ohm, 5 W mono enclosed loudspeaker; exact MPN not supplied</td><td>Basic audibility testing. It is not the final ND105-4, tweeter or passive radiator.</td></tr>
<tr><td>USB cable</td><td>Pi USB host to the Flex USB-C connection near reset, visible in bench photograph and confirmed by enumeration</td><td>USB data and bus power. Exact cable SKU not recorded.</td></tr>
<tr><td>Jumper leads</td><td>Keith says power leads are jumper wires securely clamped in the terminals</td><td>Accepted as the current temporary bench connection. Do not keep misidentifying the insulated housings as bare wire insertion.</td></tr>
<tr><td>22 AWG wire</td><td>Already owned by Keith</td><td>Available hookup material; ownership does not mean every current lead is this wire.</td></tr>
<tr><td>Flashing bridge</td><td>No jumper cap was in the shopping list; one female-to-female lead was used to bridge J2 pins 1 and 2 for recovery</td><td>Removed for normal boot. The omission was acknowledged.</td></tr>
<tr><td>Existing equipment</td><td>Arch Linux main machine, remotely accessed Mac Mimir, Bambu Lab A1 Mini printer; other Pis were busy</td><td>Development and future enclosure printing. No new Pi was assumed available from other projects.</td></tr>
</tbody></table>
<p>The Flex Amazon listing Keith asked about was <a href="https://www.amazon.co.uk/seeed-studio-Circular-4-Beamforming-Split-Board/dp/B0H94YT6MR">ASIN B0H94YT6MR</a>, because Seeed's EU stock was unavailable and the US route would not ship to him. This records the discussed listing, not a fresh seller authenticity, stock or purchase-price verification.</p>
<p>No breadboard is used for this USB bench arrangement. A solderless breadboard is not an appropriate substitute for the final CM5 carrier, high-current amplifier or high-speed module interconnect. Modules can be smoke tested with cables before ordering a PCB; that does not test every custom power or privacy circuit.</p>
''')

section('wiring', '5 Actual bench wiring and power state', r'''
<pre class="diagram">BENCH COMPUTER
Pi kit USB-C supply ──────────────► CM5 IO board POWER IN
                                    ├── CM5 on two sockets
                                    ├── cooler and case fan
                                    └── USB-A host
                                          │ USB cable
                                          ▼
                                      Flex core USB-C

SEPARATE BENCH AMPLIFIER SUPPLY
12 V 2 A supply ── barrel plug ──► Female barrel adapter
                                    + terminal ── red ───► Flex PWR +12V
                                    − terminal ── black ─► Flex PWR GND

MICROPHONES AND SPEAKER
Flex MIC connector ── supplied FPC ribbon ──► Circular-4 array
                       direct connection; no privacy interposer
Flex SPEAKER output ── two speaker wires ──► 4 Ω 5 W enclosed speaker

CM5 Wi-Fi ◄───────────────────────────────► Home network / SSH client</pre>
<p>The drawing separates the two bench power supplies. The 12 V output goes to the Flex power terminal, not to a CM5 GPIO, its 5 V input, its USB data connector or its microphone ribbon. Red is being used for positive and black for ground in this assembly; the board's plus and GND markings and the barrel adapter's actual polarity govern the wiring. No multimeter polarity or supply-current measurement has been recorded.</p>
<p>The speaker is connected to the Flex's designated two-wire speaker output. Both speaker wires belong to that output. Do not attach either speaker terminal to signal ground or a grounded oscilloscope clip. The final TAS5805M output is explicitly floating PBTL; the onboard amplifier output must also be treated according to its exact topology rather than assuming a grounded speaker negative.</p>
<p>The FPC connects the core directly to the circular array as supplied. Earlier insertion guidance was to release the latch, insert the ribbon squarely to the proper contact orientation and close the latch without forcing it; the visible blue stiffener is not an independent pinout proof. Do not hot-plug it during troubleshooting. There is currently no extra switch or interposer disconnecting microphone power and signals.</p>
<p><strong>Important power observation:</strong> Keith initially heard a tone and then pointed out that the 12 V supply was off. The initial tone therefore cannot be used as proof of external 12 V operation. He subsequently switched the 12 V supply on and confirmed this. The last reported physical state is 12 V on, with USB connected. Remote SSH cannot independently confirm a wall switch or measure its voltage. At handover, ALSA shows capture and playback stopped.</p>
<p>The metal case on the table is a development enclosure and is much larger than the intended final speaker electronics volume. Its Ethernet and HDMI sockets are development-board features; they do not reverse the Wi-Fi-only and no-display decisions for the custom device.</p>
''')

section('access', '6 Machines and SSH access', r'''
<table><thead><tr><th>Machine</th><th>Purpose</th><th>Known access</th></tr></thead><tbody>
<tr><td>Keith's main machine</td><td>Arch Linux desktop, local physical access to the bench and the native Linux app</td><td>Local user keith, home /home/keith. Do not provide Ubuntu package commands for it.</td></tr>
<tr><td>Mimir</td><td>Remote Mac holding this repository and KiCad</td><td>ssh keith@Mimir.local; Mac home /Users/keith. Keith previously viewed it through RustDesk.</td></tr>
<tr><td>ari-speaker</td><td>CM5 bench computer running Raspberry Pi OS Lite</td><td>ssh keith@ari-speaker.local; home /home/keith. Latest IPv4 192.168.96.179, a DHCP observation that may change.</td></tr>
</tbody></table>
<p>From Keith's Linux terminal, the ordinary Pi connection is:</p>
<pre>ssh keith@ari-speaker.local
# If local-name resolution fails, use the current router lease or the observed address:
ssh keith@192.168.96.179</pre>
<p>The assistant has already connected from the Mac to the Pi using the existing SSH agent. No password or new key generation was needed. Use the repository-local known-host file already populated during this session:</p>
<pre>cd /Users/keith/LocalCode/keithvassallomt/Ari/ari-speaker-hardware
ssh -o BatchMode=yes -o StrictHostKeyChecking=yes \
  -o UserKnownHostsFile=.git/ari-bench-known-hosts \
  keith@ari-speaker.local</pre>
<p>That .git file is intentionally outside the handover archive. It is host-trust state, not hardware source. A new machine or fresh checkout should verify the Pi's host fingerprint through a trusted existing session before accepting it. Do not disable host-key checking or overwrite global known_hosts as a routine fix. No private SSH keys, passwords, Wi-Fi credentials or API keys are included in this handover.</p>
<p>The native Linux app connection to the Mac is called <strong>gpt-mimir</strong>. It uses keith@Mimir.local and the Linux identity path /home/keith/.ssh/id_ed25519, not the Mac path /Users/keith/.ssh/id_ed25519. The earlier CODEX_NOT_ON_PATH problem was fixed by linking the installed bundled executable into a directory already on the Mac SSH login PATH. The recorded command was:</p>
<pre>ssh keith@Mimir.local 'ln -s /Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex /opt/homebrew/bin/codex'</pre>
<p>This command is historical, not an instruction to recreate a link that already exists. The version observed during setup was codex-cli 0.171.0-alpha.13.2. For future app troubleshooting, verify the current installed path and version. The assistant should execute routine Pi commands itself while access works; Keith is needed for speaking, listening, examining labels and physical reconnection.</p>
<p>The requested Downloads destination is on this session's Mac backend: /Users/keith/Downloads. To copy both delivered files to Keith's main Linux Downloads directory, run this from Linux using the already working Mac SSH identity:</p>
<pre>scp keith@Mimir.local:/Users/keith/Downloads/Ari-Speaker-Handover-2026-12-08.html ~/Downloads/
scp keith@Mimir.local:/Users/keith/Downloads/Ari-Speaker-Handover-2026-12-08-project-snapshot.zip ~/Downloads/</pre>
''')

section('os', '7 OS installation and recovery history', r'''
<p>The initially separate CM5 was installed on the official IO board. The kit included a case and cooler. Orientation should follow the manufacturer mechanical drawing and aligned connectors, not an invented front/back rule. The module successfully booting now establishes that the currently assembled connection works; no detailed mechanical fit qualification for the custom enclosure follows.</p>
<p>The CM5 eMMC was initially blank. For USB recovery, J2 pins 1 and 2 on the IO board were bridged using a female-to-female lead because a cap had not been included in the shopping list. The relevant illustrated reference was <a href="https://emteria.com/hs-fs/hubfs/cm5-jumper.jpg?height=357&amp;name=cm5-jumper.jpg&amp;width=555">the CM5 IO recovery jumper photograph</a>. It is the recovery header, not an arbitrary pair on the 40-pin GPIO header.</p>
<p>On Arch, Raspberry Pi Imager 2.0.12 was installed. Running a Qt GUI through sudo produced display authorization and xcb plugin errors. The working invocation reported in the chat was:</p>
<pre>env -u DISPLAY rpi-imager</pre>
<p>No xhost security relaxation was used. Imager's direct RPIBOOT/Fastboot path found the module, but image customization failed twice with “Failed to mount boot partition ... Device not found: /dev/mmcblk0p1”. This was not treated as evidence that the image was fully configured. References consulted were <a href="https://github.com/raspberrypi/rpi-imager/issues/1795">the display issue</a> and <a href="https://github.com/raspberrypi/rpi-imager/issues/1796">the boot partition issue</a>.</p>
<p>The working route was the official usbboot mass-storage gadget, built and run on Arch after closing Imager:</p>
<pre>sudo pacman -S --needed git gcc make pkgconf libusb
git clone --recurse-submodules --shallow-submodules --depth=1 \
  https://github.com/raspberrypi/usbboot ~/ari-usbboot
cd ~/ari-usbboot
make
sudo ./rpiboot -d mass-storage-gadget64</pre>
<p>The log ended “Second stage boot server done”. The eMMC appeared on Linux as <strong>/dev/sda, 29.1 G, Raspberry Pi multi-function USB device, USB transport</strong>. Keith's main storage comprised NVMe drives and must not be confused with this removable gadget. /dev/sda is historical enumeration and must be reidentified with lsblk before any future write.</p>
<p>Imager then wrote Raspberry Pi OS Lite 64-bit Trixie through that ordinary mass-storage device. Personalization set hostname ari-speaker, username keith, GB localization, Wi-Fi and SSH public-key access. The chosen network was the 2.4 GHz network rather than Keith's primary 5/6 GHz WPA3-only MLO network. This is a practical bring-up choice, not a claim that every future dual-band configuration is impossible.</p>
<p>Before normal boot, the boot filesystem was mounted temporarily at /mnt/ari-boot and the external antenna setting was appended:</p>
<pre>[all]
dtparam=ant2</pre>
<p>The filesystem was unmounted, the Linux recovery USB connection was removed, the recovery bridge was removed, and the Pi was powered normally from its own supply. Keith logged in successfully. The handover live probe still finds dtparam=ant2 in /boot/firmware/config.txt.</p>
<p>Current observed OS details: Debian GNU/Linux 13 Trixie, DEBIAN_VERSION_FULL 13.8, aarch64; kernel 6.18.65+rpt-rpi-2712, build #1 SMP PREEMPT, Debian 1:6.18.65-1+rpt1 dated 27 November 2026. This is the Raspberry Pi OS Lite installation chosen during bring-up; /etc/os-release reports its Debian base. ALSA utilities are 1.2.14, Python is 3.13.5 and dfu-util is 0.11.</p>
''')

section('firmware', '8 Flex firmware and exact current USB interface', r'''
<p>The device arrived as <strong>reSpeaker Flex XVF3800 C16K6Ch</strong>. Its playback accepted S16_LE, two channels at 16 kHz; capture accepted S16_LE, six channels at 16 kHz. This was the factory firmware state, not the intended 48 kHz bench profile.</p>
<p>The update used the manufacturer's <strong>USB Circular-4 48 kHz two-channel v1.0.4</strong> image. It was not a linear-array image and was not the I2S image intended for later digital wiring. The retained identity is:</p>
<pre>Repository commit: 99a5047129c158beb655daf5f38b325ebef0974a
Path: xmos_firmwares/usb/v1.0.4/respeaker_flex_usb_c48k2ch_v1.0.4.bin
Size: 933888 bytes
SHA256: 59d601a8848d479ef381c9c59d58e55de8933f9beb2b52b8e8ca3db743239b17
Git blob: a2356a3ee03dca7990db37a0f98948dd16d6f881
Pi copy: /home/keith/ari-flex-48k.bin</pre>
<p><a href="https://raw.githubusercontent.com/respeaker/reSpeaker_Flex/99a5047129c158beb655daf5f38b325ebef0974a/xmos_firmwares/usb/v1.0.4/respeaker_flex_usb_c48k2ch_v1.0.4.bin">Pinned upstream binary</a>. Metadata is in references/firmware/reSpeaker-Flex/usb-c48k2ch-v1.0.4-source.json. The Mac cache is .git/ari-bench-firmware/respeaker_flex_usb_c48k2ch_v1.0.4.bin and is excluded from the project archive. The pinned download and SHA256 provide reproducibility without treating this firmware as an Ari-owned redistribution.</p>
<p>Keith's supplied DFU list showed VID:PID 2886:001e, interface 4, alt 1 “reSpeaker DFU Upgrade” and alt 0 “reSpeaker DFU Factory”, serial 100005504261800365. The verified download was flashed with:</p>
<pre>sudo dfu-util -R -e -a 1 -D ari-flex-48k.bin</pre>
<p>The supplied log reported 933888 bytes, 100 percent transfer, Download done and no DFU error, then reset to runtime. The invalid DFU suffix signature message was a warning in dfu-util 0.11; the subsequent successful runtime enumeration was checked rather than assuming the warning meant failure. This is a historical write command, not a required next step.</p>
<table><thead><tr><th>Current interface field</th><th>Observed value</th></tr></thead><tbody>
<tr><td>Product</td><td>reSpeaker Flex XVF3800 C48K2Ch</td></tr>
<tr><td>Runtime USB identity</td><td>2886:001d, earlier descriptor read bcdDevice 1.04</td></tr>
<tr><td>ALSA identity</td><td>Card 2 at observation; stable card name C48K2Ch, device 0</td></tr>
<tr><td>Playback</td><td>S16_LE, 2 channels, 48000 Hz, interface 1, endpoint 0x01 OUT, SYNC</td></tr>
<tr><td>Capture</td><td>S16_LE, 2 channels, 48000 Hz, interface 2, endpoint 0x81 IN, SYNC</td></tr>
<tr><td>USB speed and interval</td><td>High speed, 500 microsecond packet interval</td></tr>
<tr><td>Current state</td><td>Playback Stop and Capture Stop during the handover probe</td></tr>
</tbody></table>
<p>Prefer hw:C48K2Ch,0 over assuming card number 2 will never change. HDMI devices are cards 0 and 1 in the current enumeration. A 48 kHz USB endpoint does not prove 24 kHz acoustic bandwidth, high-fidelity music through the onboard DAC, a working final I2S route or a passed AEC test.</p>
''')

section('levels', '9 Gain settings and the low volume discussion', r'''
<p>There are separate stereo channel and mono master playback controls. Both currently read raw 50 on a 0 to 60 scale, displayed as 83 percent and −10 dB, with playback enabled. The stereo and master capture controls both read 60, displayed as 100 percent and 0 dB, enabled.</p>
<table><thead><tr><th>ALSA control</th><th>Current raw and display</th><th>Interpretation</th></tr></thead><tbody>
<tr><td>PCM,0 left and right</td><td>50 / 60; 83%; −10 dB; on</td><td>Per-channel playback attenuation</td></tr>
<tr><td>PCM,1 mono</td><td>50 / 60; 83%; −10 dB; on</td><td>Master playback attenuation</td></tr>
<tr><td>Headset,0 left and right</td><td>60 / 60; 100%; 0 dB; on</td><td>Capture channel setting</td></tr>
<tr><td>Headset,1 mono</td><td>60 / 60; 100%; 0 dB; on</td><td>Capture master setting</td></tr>
</tbody></table>
<p>The assistant initially set both playback controls to −30 dB. This was excessively quiet for the requested listening check. Master playback was increased through −20 dB and −14 dB, the stereo control through −18 dB, and eventually both reached −10 dB. Keith asked whether the speaker was quiet or the assistant was being overly cautious; the assistant acknowledged cautious attenuation.</p>
<p>83 percent is a position on ALSA's control scale, not 83 percent of the 5 W rating or of available acoustic loudness. USB descriptors show master and L/R volume controls in the playback feature unit, so both attenuation stages must be considered; their actual implementation has not been electrically measured. Source file level, DSP gain, codec gain, supply and loudspeaker sensitivity also matter. Do not report a measured wattage from these percentages.</p>
<p>For audibility, one 10-second capture was multiplied by eight in software and hard limited to an absolute sample value of 8191, approximately −12 dBFS, then replayed. Later, the selected channel from the double-talk recording was multiplied by two and similarly limited. These modified files are listening aids, not untouched evidence for distortion, clipping or AEC measurement. The original recordings remain separate.</p>
<p>The Flex's nominal 10 W amplifier and the temporary 5 W speaker do not justify setting every gain to maximum. Conversely, low replay volume cannot be blamed on the speaker until routing and gain staging are known. No output voltage, delivered electrical power or SPL has been measured. Read the codec and processing settings next instead of blindly escalating playback level.</p>
''')

section('tests', '10 Tests actually performed and what they show', r'''
<table><thead><tr><th>Test</th><th>Observed result</th><th>Conclusion and boundary</th></tr></thead><tbody>
<tr><td>CM5 recovery and OS write</td><td>Mass-storage route worked; bootfs/rootfs visible; normal boot and SSH succeeded</td><td>Purchased development hardware boots. No custom carrier test.</td></tr>
<tr><td>Factory USB enumeration</td><td>C16K6Ch, capture six channels and playback two at 16 kHz</td><td>Identifies arrival firmware; not a failure of Linux.</td></tr>
<tr><td>USB firmware update</td><td>Checksum OK, DFU transfer completed, C48K2Ch runtime and 48 kHz stream confirmed</td><td>Chosen USB image is operating.</td></tr>
<tr><td>440 Hz tone</td><td>Keith heard it; first audible result was later reported with external 12 V off</td><td>Basic playback path exists. Do not label first tone as a 12 V amplifier test.</td></tr>
<tr><td>10-second microphone capture</td><td>Nonzero speech-like signal on both channels, no near-full-scale samples in that recording</td><td>Capture path exists; exact source routing still unknown.</td></tr>
<tr><td>Voice replay and gain adjustment</td><td>Initially inaudible or very low; after boosting and increasing playback settings, Keith heard his voice and said “adequate”</td><td>Basic record/replay works. No music quality acceptance.</td></tr>
<tr><td>32-second full-duplex recording</td><td>Two playbacks and one recording completed with exit 0 and no reported ALSA xruns</td><td>Simultaneous USB playback and capture function at the command level.</td></tr>
<tr><td>Double-talk listening</td><td>Keith said his new phrase was unclear in the final replay</td><td>Intelligibility and AEC remain unresolved; do not call this passed.</td></tr>
<tr><td>Privacy interposer, final I2S, custom power, final acoustics</td><td>Not built or exercised</td><td>No physical result exists for these functions.</td></tr>
</tbody></table>
<p>The tone command used was:</p>
<pre>speaker-test -D plughw:C48K2Ch,0 -c 2 -r 48000 -t sine -f 440 -l 1</pre>
<p>The first capture was /tmp/ari-mic-check-20261208.wav: 48 kHz, 16-bit stereo, 10 seconds, 480000 frames. Channel 1 RMS was −37.66 dBFS and peak −11.46 dBFS; channel 2 RMS was −35.73 dBFS and peak −12.11 dBFS. Neither had samples at the near-full-scale threshold used in the analysis.</p>
<p>The full-duplex capture was /tmp/ari-full-duplex-20261208.wav: 32 seconds, 1536000 frames. The old boosted 10-second voice clip was played at approximately 4.000–14.004 seconds and 16.004–26.008 seconds. Keith was asked to stay quiet during the first and speak a new phrase during the second, for example “Ari, can you hear me while you're talking?” The exact acoustic scene, speaking distance and compliance with each interval were not independently observed.</p>
<table><thead><tr><th>Capture window</th><th>Channel 1 RMS / peak</th><th>Channel 2 RMS / peak</th></tr></thead><tbody>
<tr><td>Whole 32 seconds</td><td>−33.64 / 0.00 dBFS; 33 near-full-scale samples</td><td>−37.58 / −11.83 dBFS; none near full scale</td></tr>
<tr><td>First playback, quiet requested, 4–14 seconds</td><td>−60.12 / −38.67 dBFS</td><td>−37.60 / −12.48 dBFS</td></tr>
<tr><td>Second playback, speech requested, 16–26 seconds</td><td>−28.59 / 0.00 dBFS; 33 near-full-scale samples</td><td>−34.15 / −11.83 dBFS</td></tr>
</tbody></table>
<p>Channel 1 was much quieter during the first playback and peaked at full scale during the second. This difference is a reason to inspect routing and processing, not proof of which channel is raw, beamformed or an echo reference. Channel 1 has evidence of brief saturation; do not repeat the first recording's “no clipping” finding as a claim about the double-talk recording. No AEC-off or raw-microphone comparison was made, no calibrated far-end reference was measured, and no defensible ERLE figure was calculated.</p>
<p>After the 16–26 second channel-1 excerpt was replayed alone, Keith answered “No, it was unclear” to whether his new phrase was clearly audible. The bench work then paused for this handover. Device routing has not yet been read or corrected, and the vendor control dependency has not been installed.</p>
''')

section('files', '11 Bench files and repeatable diagnostic commands', r'''
<table><thead><tr><th>Pi path</th><th>Content and treatment</th></tr></thead><tbody>
<tr><td>/tmp/ari-mic-check-20261208.wav</td><td>Original 10-second stereo capture, unboosted</td></tr>
<tr><td>/tmp/ari-mic-check-20261208-audibility.wav</td><td>Original samples times eight, capped at ±8191, for hearing the recording</td></tr>
<tr><td>/tmp/ari-full-duplex-20261208.wav</td><td>Original 32-second simultaneous capture</td></tr>
<tr><td>/tmp/ari-full-duplex-20261208.json</td><td>Timed playback events, exit status and per-second RMS analysis</td></tr>
<tr><td>/tmp/ari-full-duplex-speech-20261208.wav</td><td>Unmodified stereo 16–26 second excerpt</td></tr>
<tr><td>/tmp/ari-full-duplex-channel1-listen-20261208.wav</td><td>Channel 1 excerpt, times two and capped at ±8191, duplicated into stereo</td></tr>
<tr><td>/home/keith/ari-flex-48k.bin</td><td>Verified vendor firmware file retained on Pi</td></tr>
</tbody></table>
<p>/tmp is temporary and these audio files may disappear on reboot or cleanup. Their presence and sizes were checked at handover. They contain private voice audio, were not downloaded into the repository or handover, and were not sent to external transcription or AI services. Preserve them on Keith's own machine if he wants them retained before reboot; a fresh test should use new filenames rather than overwrite the originals.</p>
<p>These read-only commands are suitable for continuing diagnostics after SSH:</p>
<pre>hostname
uname -a
cat /etc/os-release
arecord -l
aplay -l
amixer -c C48K2Ch scontents
cat /proc/asound/card2/stream0
sha256sum /home/keith/ari-flex-48k.bin
python3 -c 'import importlib.util; print(importlib.util.find_spec("usb"))'</pre>
<p>At handover the final dependency command yields no PyUSB module. The manufacturer Python host-control tool requires PyUSB and libusb. Do not silently install dependencies: AGENTS.md requires explicit authorization. A concise request for the one needed package is appropriate if that route is selected; already authorized routine commands do not need repeated permission.</p>
<p>Once dependencies are available and the pinned official tool has been obtained and inspected, the documented read operations to start with are:</p>
<pre># Proposed next diagnostics; NOT run against the device yet
python3 xvf_host.py VERSION
python3 xvf_host.py AUDIO_MGR_OP_L
python3 xvf_host.py AUDIO_MGR_OP_R
python3 xvf_host.py SHF_BYPASS
python3 xvf_host.py PP_AGCONOFF
python3 xvf_host.py PP_AGCGAIN
python3 xvf_host.py AIC3104_HP_LEVEL
python3 xvf_host.py AIC3104_LINEOUT_LEVEL</pre>
<p>The <a href="https://github.com/respeaker/reSpeaker_Flex/blob/99a5047129c158beb655daf5f38b325ebef0974a/python_control/README.md">official pinned control README</a> documents that AUDIO_MGR_OP_L and AUDIO_MGR_OP_R choose category and source independently. Category 6 includes processed beams, with source 3 automatic selection; category 1 includes raw microphones. These examples explain why stereo channels must be identified, not averaged blindly. Omitting --values reads a setting. Do not execute example writes, SAVE_CONFIGURATION or CLEAR_CONFIGURATION merely to inspect it; first retain the current configuration and understand the change.</p>
<p>For a later deliberate capture, the already proven hardware format is S16_LE, 48000 Hz, two channels. An example command is <code>arecord -D hw:C48K2Ch,0 -f S16_LE -r 48000 -c 2 -d 10 /tmp/ari-new-test.wav</code>; replay with <code>aplay -D hw:C48K2Ch,0 /tmp/ari-new-test.wav</code>. These are examples for a future announced test, not evidence that an additional test ran during the handover.</p>
''')

section('architecture', '12 Complete proposed custom hardware architecture', r'''
<pre class="diagram">                    External certified compact USB-C wall supply
                                        │
                      PD negotiation and protected power path
                    STUSB4500 + default inhibit + TPS259470A
                                        │
                      ┌─────────────────┴──────────────────┐
                      │                                    │
                5 V buck rail                       Amplifier power
                 TPS56838                                 │
          ┌───────────┼─────────────┐                      │
          ▼           ▼             ▼                      ▼
     CM5 module   switched 5 V   auxiliary 3.3 V         TAS5805M
     Linux host    Flex / LEDs  amplifier / privacy     mono PBTL
          │           │                                    │
          │           ▼                                    ▼
          │      Flex XVF3800 core                    LC output filter
          │           │                                    │
          │     physical microphone                       ▼
          │     power and signal cutoff             Passive crossover
          │           │                              ┌─────┴─────┐
          │           ▼                              ▼           ▼
          │      Circular-4 array                  ND105-4     ND20FA-6
          │                                      bass/mid      tweeter
          │
   Final mono 48 kHz render ─────► amplifier digital input
          └─────────────────────► Flex playback reference
   Flex processed capture ──────► CM5 speech input

   Hardware cutoff ──► independent red indication
   CM5 GPIO / SPI  ──► controls and programmable RGB ring</pre>
<p>The diagram is the current primary design direction, not the current bench cabling. The final main PCB is intended to integrate module sockets, protected input power, regulation, digital amplification, rail and control isolation, controls and internal service/debug connections. Separate controls/ring and microphone interposer boards are allowed for mechanical and acoustic reasons. The 13 schematic sheets do not freeze how many physical boards will be made.</p>
<p>The official CM5 IO revision 2 design is the module-interface starting point. The original archive and extracted files are preserved with their notices. Ari's new circuit is not an official Raspberry Pi carrier or a verified clone. Earlier CM4 reference work remains useful background but is not proof of CM5 pin interchangeability or current ratings.</p>
<p>The fallback accepted at Stage 1 is host USB to Flex, Flex headphone/DAC output to a separate suitable <strong>analogue-input</strong> power amplifier, then the passive loudspeaker system. Its exact amplifier remains TBD. This would be an alternative branch, not an extra amplifier added to the current primary cost. A Flex analogue output cannot feed the TAS5805M's digital SDIN. The onboard speaker output is amplified, floating and unsuitable as an ordinary line-level connection; an attenuated differential interface would require its own justified circuit and is not the selected fallback.</p>
<p>The temporary bench uses the Flex's own small amplifier and 5 W speaker only to establish basic audio operation. It does not commit the final product to 5 W or 10 W, replace the intended music architecture or validate the proposed digital branch.</p>
''')

section('sheets', '13 Editable schematic scope and exact file map', r'''
<p>Open <code>hardware/mainboard/Ari-Speaker.kicad_pro</code> in KiCad, then the root <code>Ari-Speaker.kicad_sch</code>. The recorded tool version is KiCad 10.0.8 on macOS arm64. Draft 0.2.2 has 13 sheets including the root, 194 symbol units, 190 physical references and three virtual power-source markers. The generator reports 877 total explicit pin dispositions; the exported physical-component review contains 874, excluding virtual markers. These are different counts with different scope, not evidence that three physical pins are missing.</p>
<table><thead><tr><th>File</th><th>Drawn circuit</th><th>Concrete remaining issues</th></tr></thead><tbody>
<tr><td>Ari-Speaker.kicad_sch</td><td>Root hierarchy and project integration</td><td>Complete all functional boundaries before release</td></tr>
<tr><td>01_CM5.kicad_sch</td><td>Official module symbol, all 200 pin dispositions, power, GPIO, native button, internal host and separate recovery pair</td><td>Pinmux, connector current/footprints, decoupling and ESD</td></tr>
<tr><td>02_5V_Converter.kicad_sch</td><td>T PS56838 buck support and separate amplifier 3.3 V supply</td><td>Effective capacitance, loop, EN sequencing, loss and temperature</td></tr>
<tr><td>03_Domains.kicad_sch</td><td>Peripheral gating, reverse blocking and host rail supervision</td><td>Inrush, faults, service power and brownout behavior</td></tr>
<tr><td>04_Audio_Domains.kicad_sch</td><td>Shared I2S intent, amplifier signal and I2C isolation, fault observation</td><td>Actual Flex pad map, clocks, framing and boundary isolation</td></tr>
<tr><td>05_Digital_Amplifier.kicad_sch</td><td>TAS5805M mono PBTL, bootstraps, bypass and output LC</td><td>DSP configuration, gain, startup, filter and crossover load</td></tr>
<tr><td>06_Controls_Lighting.kicad_sch</td><td>Encoder, ordinary controls, native power button and LED data translation</td><td>Exact mechanical parts, protection and debounce</td></tr>
<tr><td>07_LED_Ring.kicad_sch</td><td>24 addressable LEDs and local bypasses</td><td>Footprints, placement, actual timing/current and noise</td></tr>
<tr><td>08_Privacy.kicad_sch</td><td>24-contact FPC transcription, 11 isolated signals, switched mic supply, red indicator and one-way status</td><td>Actual mating parts, orientation, 4PDT switch and every-path validation</td></tr>
<tr><td>09_Privacy_Power.kicad_sch</td><td>Reverse-blocking supply OR and hardware-enabled privacy logic rail</td><td>Service reachability, leakage and transition behavior</td></tr>
<tr><td>10_USB_C_Power.kicad_sch</td><td>PD controller and eFuse with candidate thresholds and ramp settings</td><td>Receptacle, fuse, TVS, CC ESD and full source/load qualification</td></tr>
<tr><td>11_Power_Permit.kicad_sch</td><td>Default inhibit, DNP run link, service LDO and buck startup clamp</td><td>Verified NVM, ramp/fault behavior and full-temperature margins</td></tr>
<tr><td>12_PD_Service.kicad_sch</td><td>Programming bus, pull-ups, reset, discharge paths and fault testpoint</td><td>Real fixture, pulse-rated parts and programming/discharge tests</td></tr>
</tbody></table>
<p>The full schematic-derived BOM is <code>documentation/stage2/DRAFT_SCHEMATIC_BOM.csv</code>; the complete pin disposition table is <code>reports/stage2/pin-net-review.csv</code>. Its 877 rows include 874 physical-component pin dispositions and three virtual source-marker pins. Both files are embedded below. The root project source and all sheets are included in the snapshot. U101 represents the module and its two socket interfaces in the draft; 190 drawn physical references are not a claim of 190 fully specified assembly placements. Symbol placeholders and logical ports are not released footprints or confirmed physical Flex connections.</p>
<p>The retained current PDF and XML netlist are under <code>reports/stage2/checks/20261127T184805218806/</code>, named <code>Ari-Speaker-review.pdf</code> and <code>Ari-Speaker.xml</code>. That directory also holds raw ERC, command outputs, connectivity and visual-review records. <code>reports/stage2/latest-checks.json</code> points to this exact run. Earlier faulty drafts and genuine reports are retained; do not use a convenient older PDF as the latest design.</p>
''')

section('parts', '14 Working component selection and exclusions', r'''
<p>This is a readable summary. The embedded BOMs retain every current reference, candidate value, MPN, package, dated source and selection status. A line with TBD remains unresolved. No one should buy all historical alternatives or assume the draft BOM is an assembly-ready shopping basket.</p>
<table><thead><tr><th>Function</th><th>Working part or candidate</th><th>Important condition</th></tr></thead><tbody>
<tr><td>Compute and sockets</td><td>Raspberry Pi CM5104032; 2 × Amphenol 10164227-1001A1RLF</td><td>Official CM5IO reference choice; qualify actual mated pair current, footprint and assembly</td></tr>
<tr><td>Microphone module</td><td>Seeed 100005504 Flex Circular-4 no XIAO</td><td>Purchased module; do not replace with bare XMOS</td></tr>
<tr><td>Digital amplifier</td><td>TI TAS5805MPWPR, HTSSOP-28 exposed pad</td><td>Proposed mono PBTL, not purchased or bench tested</td></tr>
<tr><td>Amplifier LC</td><td>2 × Bourns SRP1038A-100M; 2 × KEMET C0805C684K5RACTU</td><td>Pre-filter PBTL candidates, current/bias/EMI/load review still open</td></tr>
<tr><td>5 V buck</td><td>TI TPS56838RPAR; SRP1038A-4R7M; 2 × GRM32ER71E226KE15L</td><td>8 A class IC does not authorize that current through CM5 sockets</td></tr>
<tr><td>PD controller</td><td>STUSB4500QTR</td><td>Standalone sink; exact NVM image not generated or verified</td></tr>
<tr><td>eFuse</td><td>TPS259470ARPWR</td><td>Replaces historical TPS26631 path in the current USB-C proposal</td></tr>
<tr><td>Preboot service rail</td><td>TPS70933DBVR</td><td>Dedicated 3.3 V programming domain; never feed raw 20 V into EN</td></tr>
<tr><td>Inhibit and startup clamp</td><td>MMBT3904LT1G; BAT54H exact suffix TBD</td><td>Temperature/bias qualification open; startup clamp is not outage hold-up</td></tr>
<tr><td>Auxiliary 3.3 V</td><td>2 × TPS7A2033PDBVR in Stage 2</td><td>Separate amplifier and privacy functions; do not parallel to CM5 3.3 V</td></tr>
<tr><td>Peripheral gate and supervisor</td><td>TPS22975DSGR; TPS3808G33DBVR</td><td>Load switch is not comprehensive overcurrent or reverse protection</td></tr>
<tr><td>Reverse blocking and privacy OR</td><td>3 × LM66100DCKR</td><td>One Flex feed and two OR devices; qualify current/drop/leakage</td></tr>
<tr><td>Host to amplifier domain</td><td>TXU0104PWR</td><td>Four forward signals; disabled state and PDN must be safe</td></tr>
<tr><td>Signal switches</td><td>TMUX1574PWR, three for privacy plus one for amplifier I2C</td><td>Different roles; no false assertion that all four belong only to microphones</td></tr>
<tr><td>Status and inverter</td><td>2 × SN74LVC1G17DBVT; SN74LVC1G04DBVR</td><td>One-way observation and enable logic, with off-state/contention review</td></tr>
<tr><td>Ring</td><td>24 × WS2812B-2020-V6; TXU0101DCKR</td><td>Exact retained LED document prints V1.4; independent privacy red LED required</td></tr>
<tr><td>Encoder</td><td>Bourns PEC11R-4215F-S0024</td><td>Candidate mechanics, not finalized control-board placement</td></tr>
<tr><td>Acoustic candidates</td><td>Dayton ND105-4, ND20FA-6, one DMA105-PR</td><td>No final crossover, acoustic guide, enclosure fit or measured sound</td></tr>
<tr><td>Final cooler and supply candidates</td><td>SC1752 passive cooler; Anker A2663 and A8757 research pair</td><td>Not the purchased bench supply; no final wattage, exact UK suffix or sufficient power proved</td></tr>
</tbody></table>
<p>Historical or nonadditive alternatives include CM4, the old Hirose socket, DMA105-4, ND140-4, PCM5102APWR plus an analogue amplifier, LTC2954 shutdown controller, USB2514B hub, Ethernet magnetics, original SN74AHCT125DR LED buffer, TPS26631 input path and its CSD19537Q3/BSS138LT1G reverse-support concept. The current design does not silently include all of them. Some older candidate rows remain in the architectural BOM explicitly marked removed, historical or alternative.</p>
<p>The exact physical 4PDT privacy switch, independent red LED, revision-specific FPC connectors, many passives, service harnesses, power receptacle/fuse/TVS/ESD parts, crossover parts, acoustic finishing and assembly details still need selection. These omissions prevent a complete assembly BOM and reliable total price.</p>
''')

section('digital', '15 Digital audio and echo reference design', r'''
<p>Every audible source must pass through one final host render path: music, radio, Spotify, Bluetooth, multi-room audio, assistant speech and alerts. Decode or resample as needed, mix stereo to mono with appropriate headroom, then apply volume, EQ, bass/excursion protection and limiting <strong>before</strong> splitting the final samples into the amplifier and AEC reference.</p>
<p>The proposed downmix is (L + R) / 2 so identical full-scale stereo channels do not acquire 6 dB at summation. EQ boosts need additional headroom. CM5 is intended as clock master, with Flex and amplifier as slaves: 48000 frames/s × 2 slots × 32 bits = 3.072 MHz BCLK. This is calculated timing, not an observed waveform.</p>
<p>The same synchronized final mono data should feed the TAS5805M SDIN and Flex playback/reference input. A separate Flex capture data line returns processed speech. Do not connect two transmitters together because an email mentions left and right channels. The proposed amplifier music path bypasses the XVF3800 speech-processing output; internal speech processing is based on 16 kHz and a 48 kHz interface does not create wider speech information.</p>
<p>Duplicating playback to an unrelated USB sound card is not automatically synchronized because each device can have its own clock. Such a design needs rate correction, buffering and delay management. No second independently clocked USB amplifier is the approved shortcut. Dynamic processing after the reference fork, amplifier clipping and speaker nonlinearity can impair cancellation even with correct digital routing.</p>
<p>Seeed confirms host-generated BCLK and LRCLK for its exact I2S c48k2ch v1.0.4 firmware, but external MCLK remains conditional. “Left-justified data alignment within each slot” does not completely distinguish ordinary I2S's one-bit delay from left-justified wire framing. Verify WS polarity, clock edge, MSB timing, valid width and padding using a complete host configuration and trace. The Pi's current successful USB audio does not test any of this.</p>
<p>Linux integration still needs the correct ASoC/device-tree configuration for a playback amplifier and capture processor sharing the bus. The presence of a TAS5805M driver in upstream Linux is reference evidence, not proof that this exact card, DSP/PBTL setup, reset sequence and boot behavior are working.</p>
<p>TAS5805M PBTL output follows the exact TI pre-filter pairings: pins 26 and 23 join before one inductor; pins 17 and 20 join before the other. Both load terminals float. All four bootstrap paths, the address strap and required filter are drawn. Correct register/DSP setup, PDN sequencing, thermal/current behavior and full crossover impedance must be reviewed before enabling a real load.</p>
''')

section('privacy', '16 Physical microphone privacy in detail', r'''
<p>The privacy requirement is a genuine electrical cutoff independent of Linux, the Ari application and microphone firmware, while preserving music playback. A software mute, GPIO command, stock firmware button or addressable red ring is insufficient evidence.</p>
<p>The originally considered integrated circular XVF3800 array did not expose an independently verified microphone-only cutoff boundary; its software-writable mute behavior and available clock profiles were also concerns. The Flex's separate microphone board provides a practical place for an interposer. Keith approved changing the component to Flex. That approval does not prove the interposer circuit.</p>
<p>The public 24-contact transcription identifies MIC_VDD on contacts 1 and 2, clock on 4, eight possible data contacts on 6/8/10/12/14/16/18/20, GPIOs on 22/23 and grounds on the remaining contacts. <strong>This is a research transcription, not a mating-orientation or footprint approval.</strong> Verify numbering from the correct view, cable contact sides, board revision and actual connector drawing before building it.</p>
<p>The proposed maintained multipole physical switch interrupts microphone power and independently commands three four-channel TMUX1574 devices to disconnect all eleven non-ground signal paths: clock, eight potential data lines and both reserved GPIOs. Keep grounds continuous. Disconnect unused signals too, because otherwise they can provide a future or accidental backfeed path. The hardware control defaults to isolation and is not wired to a host/XMOS output that could override it.</p>
<p>Another physical pole powers a separate red indicator from a protected supply available independently of software ring control. A one-way buffer lets Linux observe switch state, but driving the GPIO must not change isolation or the indicator. The proposed 4PDT switch is a functional placeholder without an invented manufacturer pin number or selected MPN. Indicator visibility, LED Vf, resistor and contact behavior remain to qualify.</p>
<p>Opening only VDD while clock and data remain connected can back-power microphone electronics through protection structures. The complete boundary therefore needs discharge, off-state leakage, pull-up, service-power, USB and host GPIO checks. The separate privacy logic supply uses reverse blocking/OR and a hardware-enabled 3.3 V rail in the draft, so the electrical boundary also needs testing with alternative power sources connected.</p>
<p>Seeed says MIC_VDD is 3.3 V and the two GPIOs are presently unused. The controlling English Infineon IM69D130 datasheet revision 1.0 dated 19 December 2017 specifies 1.62–3.6 V operation. Its higher-voltage temperature condition matters: for VDD above 3.0 V, the reviewed ambient absolute limit is 70°C. Neither a cable's 80°C marking nor another supply condition authorizes hotter microphones.</p>
<p>Privacy validation must inspect the actual rail and every injection path, including hostile software output settings, all raw capture channels and old buffered samples, not just silence in a processed output. Check live, muted, boot, crash, reset, disconnected cable, service power, switch bounce, reconnect and unmute recovery. Verify music/reference continues and processing reconverges after microphones return. The red indicator currently means the mechanical cutoff selection; it is not an independent proof that every contact or isolator is healthy.</p>
<p>No privacy interposer exists in the present bench wiring. The supplied microphone ribbon is direct. Do not describe this prototype as physically private yet or add a commercial single-fault certification programme beyond the agreed personal-prototype scope.</p>
''')

section('power', '17 Proposed power system and unresolved limits', r'''
<p>The final device should use one compact external certified supply. The original approximately 19 V / 65 W suggestion evolved into a 90 W desktop-brick proposal based on conservative allocations; Keith rejected its size and questioned the wattage. The large-brick default is withdrawn. Compact 60–65 W class USB-C is being investigated; neither 65 W nor reduced audio capability is creator-approved as a final engineering result.</p>
<p>The current draft raw USB-C VBUS supplies STUSB4500 and TPS259470A input. A separate TPS70933 service regulator supports programming before Linux. The PD controller must negotiate a suitable contract before enabling full loads. Q1101 inhibits eFuse EN by default. <strong>R1101 is DNP in the schematic and exported netlist</strong>, so the unverified controller cannot enable the main path through that link. Do not fit it merely to make a first power-up work.</p>
<p>The qualification profile requests PDO1 5 V / 0.5 A for negotiation and PDO2 20 V / 3.25 A, disables PDO3 and uses POWER_ONLY_ABOVE_5V = 1. It uses VBUS_EN_SNK rather than assuming POWER_OK alone safely deasserts on detach. The JSON profile is a list of desired settings, not a generated or verified 40-byte NVM image. A retained upstream NVM example must not be flashed as the Ari configuration.</p>
<p>The service header is a dedicated 3.3 V open-drain programming bus with GND, target reference output, SCL, SDA, ALERT and RESET. It is not galvanically isolated and is not connected directly to the CM5 I2C bus. Its reference contact is not an input for a second external supply. Initial programming should use 5 V with the run link absent, followed by reset and independent readback of the exact retained bytes/hash.</p>
<table><thead><tr><th>Candidate screen</th><th>Calculated result</th><th>Unresolved condition</th></tr></thead><tbody>
<tr><td>Buck output</td><td>Nominal 5.052 V</td><td>Effective MLCC capacitance, loop, ripple and transient tests</td></tr>
<tr><td>UVLO 140 kΩ / 10 kΩ</td><td>Rising 17.698–18.393 V</td><td>Static resistor/threshold/leakage model, not controller verification</td></tr>
<tr><td>OVLO 169 kΩ / 10 kΩ</td><td>Rising 21.119–21.950 V; falling 19.207–20.031 V</td><td>Transient let-through and hysteretic recovery at ordinary 20 V</td></tr>
<tr><td>RILM 1.13 kΩ 0.1%</td><td>Nominal 2.950 A; modeled 2.653–3.249 A</td><td>Low corner is below the old 25 W simultaneous-load demand of 2.730 A</td></tr>
<tr><td>10 nF slew capacitor</td><td>Nominal 0.2 V/ms, 100 ms to 20 V</td><td>Actual waveforms, loads and thermal safe operating area</td></tr>
<tr><td>440 µF illustrative load</td><td>88 mA capacitive inrush, 0.088 J stored at 20 V</td><td>Chosen allowance rather than measured system capacitance</td></tr>
<tr><td>Discharge</td><td>1 kΩ raw path and 470 Ω protected path; 22 V protected example 0.1065 J</td><td>Pulse-rated MPNs, timing, residual loads and internal resistance</td></tr>
</tbody></table>
<p>AUXOFF and the BAT54H startup clamp delay the existing buck enable during the protected rail ramp. The unpowered AUXOFF limit does not guarantee immediate buck-off during rundown. This is not a battery or a capacitor-backed clean-shutdown system. Normal shutdown uses CM5 native PWR_BUT; power-failure data integrity remains to test.</p>
<p>The raw-side protection gap is real: an eFuse cannot protect its own input or an upstream STUSB4500 VDD from an unbounded surge. Receptacle, fuse, TVS, CC ESD, energy path and source behavior must be selected together. A nominal “20 V TVS” label does not prove a safe clamp voltage.</p>
<p>The retained allocation reserves 12.5 W for CM5, 3 W for Flex, 7.2 W for the comparison ring and 2 W for carrier/controls: 24.7 W at 5 V, or 4.94 A, with a chosen 20 percent current screen giving 5.928 A. These are allocations, not measured loads. With assumed 90 percent buck and 88 percent amplifier efficiency, 20 W audio gives 50.67 W input or 60.81 W with that margin; 25 W gives 56.35 / 67.62 W. Using published ring working-current arithmetic instead gives a 25 W example of 53.15 / 63.78 W. None proves every real load corner fits a 65 W supply.</p>
<p>A 3.25 A USB-C contract needs a suitably rated electronically marked cable above 3 A; the exact chosen charger and cable must be qualified together. Brownout loops, unplug/replug, default 5 V, insufficient profiles, renegotiation, faults and restoration all remain tests. Do not change the intended music performance silently to make the current resistor fit.</p>
''')

section('acoustics', '18 Loudspeakers enclosure and thermal design', r'''
<p>The final working acoustic candidate is a Dayton ND105-4 4 Ω bass/midrange driver, ND20FA-6 6 Ω tweeter and one DMA105-PR passive radiator, with passive crossover and deliberate radial sound-spreading geometry. It is a proposal. None of these final acoustic parts is established as purchased in the chat. The current tiny enclosed 5 W speaker is only a test load.</p>
<p>ND105-4 manufacturer dimensions are 105 mm outside diameter and 67 mm depth; nominal Xmax is 4 mm and swept volume 20.6 cm³. ND20FA-6 is approximately 45 mm diameter and 15 mm depth. The existing front-facing concept did not establish the desired all-around response. A radial two-way with suitable guides is the current study; four tweeters at roughly 90 degree intervals remain a comparison, with extra space, cost and interference concerns.</p>
<p>For four identical 6 Ω tweeters, two series pairs in parallel give nominal 6 Ω; four in parallel would give 1.5 Ω and is not the proposed load. The complete frequency-dependent crossover impedance must be analyzed. A 4 Ω woofer label does not guarantee the whole two-way system never falls below the TAS5805M's prescribed PBTL operating load.</p>
<p>The preferred bounding box is 4.5 L, but a 150 mm diameter by 200 mm cylinder is only 3.534 L externally. With illustrative 3 mm walls, its empty inside is approximately 3.159 L before drivers, radiator, electronics, chambers, mounting and guides. A square PCB inside an illustrative 144 mm circle has a geometric maximum side of about 101.8 mm before clearances. These examples explain why an old 4 L net acoustic study or assumed 130 mm square board cannot simply be fitted.</p>
<p>The compact bass study examines 1.2, 1.6 and 2 L net air volumes, one or two radiators, 50/55/60 Hz tuning and several high-pass choices, using actual ND105-4 parameters. A 10 Vrms sweep corresponds to 25 W only into an ideal 4 Ω resistor; a real driver's impedance varies. At 55 Hz nominal PR tuning with a 65 Hz high-pass, the 1.2 L model gives 13.49 g added PR mass and 3.37 mm peak driver displacement; 1.6 L gives 6.28 g and 3.71 mm. These are linear screens, not final EQ or measured performance. Added-mass mounting, nonlinear behavior, thermal compression and tolerances remain open.</p>
<p>Use a sealed acoustic chamber, airtight joints and gaskets, while keeping electronics in a separate vented volume. Leave full driver and radiator travel plus assembly tolerance. Isolate the microphone board from speaker and fan vibration without blocking its acoustic ports. Keep the ribbon short and away from amplifier switching and speaker wiring. Printed guides must be designed and measured; a cone shape alone is not a validated waveguide.</p>
<p>Keith owns a Bambu Lab A1 Mini. PETG is the intended prototype direction, with fabric grille, damping, fasteners, inserts, feet and serviceable assembly still to design. No final print mass, CAD enclosure, final STEP export or proven cooling path exists. SC1752 is a passive cooler candidate, not evidence that CM5 can operate fanless inside the eventual speaker. RF antenna keepouts, heat spreaders, magnets and metal hardware must be checked together.</p>
''')

section('controls', '19 Controls lighting and power behavior', r'''
<p>The proposed front interface is a rotary volume dial with push function, a dedicated Ari activation button, software microphone mute and a separate maintained physical microphone cutoff. A recessed reset function and rear momentary power button complete the controls. Proposed dial presses are single play/pause, double next and triple previous. These application behaviors need implementation and debounce; a symbol in the schematic does not provide the software.</p>
<p>Normal power press should request clean Linux shutdown or turn the device on. A long hold should force off if the system hangs. CM5 native PWR_BUT is the working circuit direction; the datasheet describes holding low longer than five seconds, but real EEPROM/OS behavior and auxiliary rail shutdown are untested. Automatic restart after power restoration is approved behavior and needs separate tests. The rear control is not a switch that directly interrupts a high-voltage line during ordinary shutdown.</p>
<p>The proposed ring has 24 Worldsemi WS2812B-2020-V6 devices around the dial. Colors requested are blue listening, purple processing, green speaking, white volume, red mute and amber error/connectivity. Brightness and night mode should be software configurable. The independent physical red privacy indicator is not part of the programmable ring and cannot be disabled by night mode or Linux.</p>
<p>The exact retained LED datasheet prints V1.4 even though the filename says 1.0. Its reviewed pin order is 1 DO, 2 GND, 3 DI, 4 VDD; an earlier generator error was corrected and its historical reports retained. The retained revision's upper supply limit is 5.3 V, notwithstanding a broader website claim. Check footprints against the drawing, not a generic WS2812 symbol.</p>
<p>The candidate data buffer is TXU0101DCKR with host 3.3 V and switched 5 V domains. Proposed SPI encoding is 1000 for zero and 1100 for one at 3.1 MHz, with a 350 µs reset-low target, chosen to fit the exact unusual published timing table. This has not been tested on Pi hardware. The I2S audio clock is separate from LED SPI.</p>
<p>Published 12 mA per color gives 0.864 A and 4.32 W for full-white 24 pixels at 5 V, but the conservative earlier 1.44 A / 7.2 W allocation remains until exact peak current and revision behavior are measured. Do not use the lower working-current number alone to shrink the supply. Return currents, local bypasses, bulk capacitance and off-state behavior need physical verification.</p>
''')

section('ai', '20 Intended AI deployment and software architecture', r'''
<p><strong>The accepted original plan is cloud APIs or an inference server on Keith's local network, without mandatory cloud dependence.</strong> Powerful onboard LLM inference is not a hardware requirement. There is no recorded final choice of AI provider, model, local inference server, speech engine, wake-word implementation or application runtime for this speaker. Do not claim Ollama, OpenAI, ElevenLabs, Whisper, Piper, a Home Assistant voice stack or a specific API is already selected or installed.</p>
<pre class="diagram">Four microphones
       │
       ▼
Flex AEC / beamforming / speech enhancement
       │
       ▼
CM5 capture service ──► local wake word / activation button
       │
       ▼
Speech recognition ──► Ari conversation and tool orchestration
                               │
                   ┌───────────┴────────────┐
                   ▼                        ▼
            Optional cloud API       Home-network AI server
                   └───────────┬────────────┘
                               ▼
                       Response and speech synthesis
                               │
Music / radio / Bluetooth ──────┤
                               ▼
                  One final render / volume / protection path
                               │
                      Speaker and shared AEC reference</pre>
<p>The diagram is an implementation plan inferred from the requirements, not an installed service map. The Flex handles acoustic processing, while CM5 runs Linux, capture/playback integration, wake activation, service orchestration, controls, network access and the final mix. LLM work primarily belongs to the configured cloud or LAN endpoint. Local STT/TTS may run on CM5 where practical, or on a LAN server; the exact split needs representative latency, CPU, memory and thermal benchmarks.</p>
<p>Cloud mode would send the configured content to the chosen remote services over the network and return text or audio. Whether that content is only recognized text or raw speech depends on the future STT/TTS design and consent/configuration. Costs, credentials, retention and internet availability are not settled in this hardware work. No service account, API key or paid inference call was set up during this bench session.</p>
<p>LAN mode would target an inference or speech service on Keith's own network, keeping those requests local according to its implementation. The speaker should allow configuration of that endpoint rather than hardcode one vendor. The exact server, protocol, authentication, model memory needs and fallback behavior remain software decisions. The hardware does not require buying a GPU or running a capable language model on the CM5.</p>
<p>No mandatory cloud dependency means the device must retain a useful configured local mode when WAN access fails. This does not mean internet radio, Spotify or cloud AI can work offline. Local controls, configuration, local audio and available LAN functions should survive; assistant capability without either cloud or LAN inference depends on what local speech/command functions are implemented.</p>
<p>Wake-word detection should normally occur locally so the device does not have to continuously stream the room to a cloud service merely to recognize activation. This follows the privacy goal and is a proposed software implementation, not an algorithm already chosen. The dedicated button provides another activation path. Hardware cutoff must prevent fresh microphone capture regardless of either service.</p>
<p>Music and synthesized speech must enter the shared render graph, including Spotify, Bluetooth and multi-room clients. They must not open an alternate hardware output that bypasses AEC reference, volume or speaker protection. PipeWire, ALSA plugins or an application mixer are possible implementation tools; none is claimed selected by the present aplay/arecord smoke test.</p>
<p>The browser UI, REST API, WebSocket API, provisioning, service restart policy, endpoint secrets, updates, multi-room clock correction and Home Assistant integration are separate software work. A future deployment would reasonably use supervised services and explicit configuration, but no named Ari systemd service was established in this session. The handover probe found ordinary OS services including SSH, Avahi, NetworkManager, Bluetooth, cron, system services and serial getty; that limited running-unit list is not a complete audit of all installed applications.</p>
''')

section('support', '21 Seeed support correspondence and missing information', r'''
<p>Keith explicitly authorized the first prepared inquiry with “yes fine”. It was submitted through Seeed's official Technical Support contact form on 25 November 2026; the form displayed a successful submission message at 22:40 UTC. No ticket number was shown. This was a website submission, not a claim that the assistant sent an SMTP email. The submitted text and confirmation record are retained in documentation/sourcing and reports/sourcing.</p>
<p>Keith later pasted a reply signed Kasun from Seeed Technical Support. It states that internal hardware schematics are not open source; the FPC carries microphone power, clock, data and two GPIOs; MIC_VDD is system VDDIO at 3.3 V; the two GPIOs are unused/reserved. The cable marking is AWM 20624, 80°C, 60 V, VW-1. That marking does not identify connector orientation, a mating MPN or acceptable operating voltage for the electronics.</p>
<p>Seeed confirms the I2S c48k2ch v1.0.4 image is a slave receiving BCLK and LRCLK from the host. Its public XIAO example is a 16 kHz host-master test with no explicit MCLK assignment; its ESP32 GPIO numbers are not Flex connector or CM5 GPIO numbers. The reply's MCLK assurance is conditional on internal-MCLK configuration, so it does not completely resolve the exact 48 kHz image.</p>
<p>The reply mentions 32-bit MSB-first slots and “left-justified” alignment, plus channel 0 left playback reference and channel 1 right processed microphone audio. Because those have different directions, it is not a complete separate TX/RX slot map. That unresolved wording must not be used to wire an output to another output or select Linux left_j blindly.</p>
<p><strong>They did not send the attachment.</strong> Keith confirmed the promised 24-pin FPC drawing was absent. It is not sitting somewhere in the project waiting to be forwarded. A follow-up draft asks for the missing drawing, exact no-MCLK confirmation, framing, separate transmit/receive channel sources and revision-specific pads. That follow-up has not been sent and no new supplier message is authorized by drafting this handover.</p>
<p>Manufacturer references and correspondence are embedded in the appendices or preserved in the snapshot, including the English controlling and Chinese supplied IM69D130 datasheets and the Seeed mechanical STEP/DXF models. Open-source Ari schematics do not imply that Seeed's internal module schematics or XMOS firmware are open source.</p>
''')

section('cost', '22 Cost position and purchasing boundaries', r'''
<p>There is no complete current prototype price. The earlier £647 all-in figure was withdrawn. The old approximately £250 aim is not a sourced basket, and the purchased development kit is not a final custom-carrier BOM. Actual paid bench prices, delivery and receipts were not given and should remain TBD.</p>
<p>The retained 26 November coverage model is historical and incomplete. For one unit, its priced parts and bare-board proxy subtotal was £330.94; an economic assembly-fee scenario gave £418.57 and a standard-fee scenario £529.85. <strong>These are neither a complete cost nor a lower-to-upper final-price range.</strong> Both fee scenarios omit necessary items, and service eligibility is unproven. Stage 2 subsequently added parts and quantities, so these figures must not be relabeled the current build cost.</p>
<p>The historical one-unit components comprised £127.27 compute module, £50.39 microphone, £55.06 three acoustic parts, £32.98 charger/cable, £4.80 passive cooler, £27.30 for 18 priced support/control/filter/socket lines including minimum buys, and £33.14 for bare-board proxies. These are dated modeled costs with stated tax/FX assumptions, not Keith's receipts or fresh quotations.</p>
<p>Missing costs include full input protection, remaining passives, FPC and service connectors/cables, physical privacy switch and independent indicator, crossover, grille/gaskets/damping, printed parts and finishing, assembly attrition/X-ray/handling where applicable, delivery, import/payment conversion, reprints and any commissioned independent review. Do not count parent architectural bundles and their child parts twice, or both primary and fallback amplifiers.</p>
<p>The procurement instruction remains: settle coherent provisional parts, show the complete one-prototype cost, and then discuss adjustments one at a time. Quantity 5/10/100 comparisons are secondary and must not become a production-readiness programme. No push, order, paid service, manufacturing upload or dependency install is authorized just because the source exists. The creator's already purchased bench parts are separate from agent spending authority.</p>
''')

section('checks', '23 Engineering checks and retained findings', r'''
<p>The current Stage 2 run at 20261127T184805218806 used KiCad 10.0.8, exported the schematic PDF and KiCad XML netlist, and ran ERC with severity-all and exit-code-violations. ERC returned <strong>exit code 5 with 7 errors, 0 warnings and 0 exclusions</strong>. It was not reported as clean. All seven are documented manufacturer-prescribed connections with remaining qualification limits.</p>
<table><thead><tr><th>Finding</th><th>Count</th><th>Recorded reason</th></tr></thead><tbody>
<tr><td>TPS22975 U301 pins 7 and 8 output to output</td><td>1</td><td>Both terminals are the same VOUT rail per manufacturer pin table and application connection</td></tr>
<tr><td>TAS5805M U501 PBTL output pairs</td><td>2</td><td>Exact TI figure 8-9 pairings before the inductors, subject to correct DSP setup</td></tr>
<tr><td>LM66100 U901/U902 common outputs</td><td>1</td><td>Manufacturer reverse-blocking OR arrangement with CE tied to common OUT</td></tr>
<tr><td>Unused LM66100 ST terminals tied to ground</td><td>3</td><td>Datasheet instructs grounding ST when unused; accurate ground-source annotation exposes the default ERC classification</td></tr>
</tbody></table>
<p>Default ignored KiCad categories are disclosed in the raw report; severity-all does not turn on every ignored category. No legitimate warning was suppressed to get a green result. The physical pin/net cross-check agrees for all 874 dispositions, including NCs, but only proves the generator's intended connectivity matches the exported drawing. It does not independently prove circuit correctness, physical pin numbering, thermal behavior or a safe footprint.</p>
<p>The 72 idealized USB power states and tolerance calculations are arithmetic screens, not PD protocol tests, SPICE results or physical qualification. Acoustic sweeps and sanity checks are also bounded mathematical calculations. The actual reference integrity check compares the original CM4IO and CM5IO extracted files with retained archives. Official reference smoke checks historically produced 791 ERC and 712 DRC findings; those are reference-board reports, not Ari reports.</p>
<p>No Ari PCB exists, so there is no Ari DRC result, impedance-routed layout, placement review, manufacturing preview or final STEP model. The independent engineer has not reviewed or signed off the present design. The December module bench success does not validate custom power, amplifier, privacy or acoustic implementation.</p>
''')

section('workflow', '24 Repository tools sources and preservation', r'''
<p>The authoritative working repository is <code>/Users/keith/LocalCode/keithvassallomt/Ari/ari-speaker-hardware</code>. Read AGENTS.md, README.md and documentation/requirements/ORIGINAL_BRIEF.md before engineering. The personal-prototype clarification governs the brief's older product/manufacturing wording.</p>
<p>At the beginning of this handover the last committed revision was <code>425c850</code>, “Set personal open-source prototype scope and practical working rules”. Recent commits include 00827c7 for the omitted Seeed attachment, 86198ee for PD circuitry and Seeed reply integration, 299c1b5 for the first Stage 2 schematic, and 804d73a for Stage 1 acceptance. December bench evidence and related README/reference updates were uncommitted at handover start. The delivered snapshot includes those working files and the handover additions; it is not presented as identical to that older commit.</p>
<p>Important scripts include build_stage2_schematic.py, run_stage2_checks.py, check_stage2_netlist.py, stage2_draft_bom.py, stage2_circuit_screens.py, stage2_usb_power_checks.py, reference_inventory.py, check_stage1.py, check_toolchain.py and the power/acoustic/cost studies. The generator rewrites the schematic sheets. Preserve manual changes before regenerating. Check scripts and current CLI help before issuing commands; historical successful invocations are in retained logs.</p>
<pre># Read-only integrity verification used for reference preservation
python3 scripts/reference_inventory.py

# Check whitespace before committing documentation changes
git diff --check

# Commands for deliberate future schematic work, not run by this handover
python3 scripts/build_stage2_schematic.py
python3 scripts/run_stage2_checks.py</pre>
<p>Use timestamped check directories and preserve genuine failing reports. Do not modify global KiCad libraries or OS security settings. The official CM5IO archive SHA256 is 48b14a6757b0edc0ac110331445f35a4212b5ce432bdcec6605c99431b59496b; its original notices and extraction are retained. Source URLs/revisions are in references/sources.json, exact file hashes in references/inventory.json and additional retrieval records under reports/sourcing.</p>
<p>The companion snapshot is a local handover copy, not a publication, Git push or manufacturing package. It includes third-party manufacturer materials for continuity with their existing notices. Before a public open-source release, verify licensing and which third-party references or firmware can be redistributed. No bare XMOS integration or firmware licensing grant is inferred from downloadable binaries.</p>
''')

section('next', '25 Immediate continuation and remaining work', r'''
<p><strong>The next practical bench action is to identify the two capture channels and inspect existing Flex processing/gain settings.</strong> Do not ask Keith to repeat louder recordings before doing that. PyUSB is absent; obtain explicit installation authorization if using the vendor Python tool. Download the exact pinned tool, retain current settings, start with read-only queries and verify behavior before writing anything. Do not save persistent configuration until its effect is understood.</p>
<ol>
<li>Read output routing, AEC bypass state, AGC and codec output settings. Explain which USB capture channel is appropriate for assistant speech. Avoid interpreting channel labels FL/FR as a complete processed/raw description.</li>
<li>Resolve the observed channel-1 saturation and unclear double-talk replay with a short controlled test. Use a distinct far-end clip and a clear new near-end phrase, reasonable speaker/mic separation and fixed settings. Ask Keith one listening question after the test, not a bundle of unrelated approvals.</li>
<li>Verify baseline speech intelligibility with the speaker quiet, then with playback. Preserve raw captures and configuration. Do not infer echo suppression solely from a quiet channel or noise gate.</li>
<li>Evaluate the module's playback bandwidth/gain path sufficiently to choose between the primary digital architecture and accepted analogue fallback. The tiny bench speaker cannot validate final bass or HomePod-like sound.</li>
<li>Continue independent schematic sections while a particular interface is unresolved. Confirm actual Flex pads, framing and MCLK before committing that boundary; select real privacy switch/FPC parts and finish the cutoff proof.</li>
<li>Resolve USB-C protection, verified NVM and source/load conflict; finish component values, footprints, amplifier setup/decoupling and crossover/load analysis.</li>
<li>Fit the acoustic and electronics arrangement inside the preferred envelope, develop thermal/RF constraints and produce a complete cost for one unit.</li>
<li>Prepare the complete schematic review with all remaining ERC findings and actual limits. Independent professional review and the creator's routing decision precede PCB work. Manufacturing submission and spending need separate explicit authorization.</li>
</ol>
<p>Tests still not performed include measured supply rails/current, true amplifier output/clipping, final I2S/full-duplex routing, physical privacy/backfeed, wake word, STT/TTS/LLM integration, mixed-source reference coverage, Bluetooth/Spotify/multi-room behavior, controls/ring, normal/forced shutdown and restoration, enclosed thermal/RF tests, final acoustic response/polar coverage, long-duration operation and custom board bring-up. These are future tests, not failures that all need solving before the next basic bench step.</p>
<p>Stages 3 and 4 are not authorized by the current scope. Stage 5 independent review preparation and Stage 6 test planning exist as requirements/documents, but no completed PCB or full independent review is claimed. Module bring-up can happen before the original six-stage sequence finishes; it must not be mislabeled as completion of the final custom-board validation stage.</p>
''')

section('working', '26 Instructions for the next assistant or engineer', r'''
<p>Keith explicitly objects to slow, repetitive approval conversations. Ask about one real creator decision at a time, execute routine authorized work, and do not end every progress update waiting for “next”. Give plain explanations tied to what he must do or choose. Do not treat him as an industrial engineering department or add commercial certification, lifecycle qualification or redundant fault requirements beyond his personal prototype.</p>
<p>Use the existing SSH connection for software inspection and commands. Tell him when an audible test will run and what single physical action is needed. Confirm the actual external power state before interpreting a quiet speaker. Do not ask him to retype commands you can execute. Physical listening feedback is necessary evidence and should be recorded accurately, including “unclear”.</p>
<p>Keep the working schematic, BOM and short concrete task list current. Record source revisions, hashes, calculations and observations beside important claims. Commit coherent milestones locally. Do not push, order, upload to a manufacturer, incur costs, install dependencies or send supplier messages without the applicable explicit authority. A follow-up draft is not permission to send.</p>
<p>Do not restart Stage 1, ask again whether CM5/Flex/Wi-Fi/mono are approved, replace accepted constraints with historical suggestions, invent a total price, identify the wrong USB image, confuse USB stereo routing with the I2S email, assume a disconnected VDD rail guarantees privacy, ground a floating speaker output, or treat ERC/netlist consistency as physical validation. Use this handover and the exact source files to continue the unfinished work.</p>
''')


def table_csv(path):
    rows = list(csv.reader(path.open(newline='')))
    if not rows:
        return ''
    head = '<thead><tr>' + ''.join('<th>'+esc(x)+'</th>' for x in rows[0]) + '</tr></thead>'
    body = '<tbody>' + ''.join('<tr>'+''.join('<td>'+esc(x)+'</td>' for x in r)+'</tr>' for r in rows[1:]) + '</tbody>'
    return '<div class="wide-table"><table>'+head+body+'</table></div>'


def build():
    DOWNLOADS.mkdir(exist_ok=True)
    source_paths = sorted(set(
        [ROOT/'AGENTS.md', ROOT/'README.md', ROOT/'mechanical/README.md', ROOT/'manufacturing/README.md']
        + list((ROOT/'documentation').rglob('*.md'))
        + list((ROOT/'documentation').rglob('*.csv'))
        + list((ROOT/'documentation').rglob('*.json'))
        + list((ROOT/'hardware').rglob('README.md'))
        + [ROOT/'references/README.md', ROOT/'references/sources.json', ROOT/'references/inventory.json']
        + list((ROOT/'references/correspondence').glob('*.txt'))
        + list((ROOT/'references/firmware').rglob('*.json'))
        + list((ROOT/'reports/bench').rglob('*.json'))
        + [ROOT/'reports/stage2/status.json', ROOT/'reports/stage2/latest-checks.json',
           ROOT/'reports/stage2/pin-net-review.csv', ROOT/'reports/stage2/circuit-screens.json',
           ROOT/'reports/stage2/usb-power-checks.json', ROOT/'reports/stage2/regeneration-check.json',
           ROOT/'reports/stage2/checks/20261127T184805218806/erc.json',
           ROOT/'reports/stage2/checks/20261127T184805218806/connectivity-review.json',
           ROOT/'reports/costs/stage1-cost-coverage.json',
           HERE/'machine-observations.json', HERE/'working-tree-at-handover.json']
    ))
    missing = [str(p) for p in source_paths if not p.is_file()]
    if missing:
        raise RuntimeError('Missing appendix source: '+repr(missing))
    appendices = []
    appendix_manifest = []
    for i,p in enumerate(source_paths,1):
        rel = p.relative_to(ROOT).as_posix()
        data = p.read_bytes()
        sha = hashlib.sha256(data).hexdigest()
        appendix_manifest.append({'path':rel,'bytes':len(data),'sha256':sha})
        rendered = table_csv(p) if p.suffix == '.csv' else '<pre class="source">'+esc(data.decode('utf-8'))+'</pre>'
        appendices.append(f'<details id="source-{i}" class="appendix"><summary>{esc(rel)}</summary><p class="metadata">Source snapshot • {len(data):,} bytes • SHA256 {sha}</p>{rendered}</details>')
    section_html = ''.join(f'<section id="{key}"><h2>{esc(title)}</h2>{body}</section>' for key,title,body in sections)
    section_html = re.sub(r'(<table>.*?</table>)', r'<div class="table-scroll">\1</div>', section_html, flags=re.S)
    toc = ''.join(f'<li><a href="#{key}">{esc(title)}</a></li>' for key,title,_ in sections)
    css = r'''
    :root{color-scheme:light;--ink:#17202a;--muted:#52616d;--line:#d6dee5;--accent:#164b70}
    *{box-sizing:border-box}body{margin:0;background:#f1f4f6;color:var(--ink);font:17px/1.65 system-ui,-apple-system,"Segoe UI",sans-serif}
    main{max-width:1100px;margin:32px auto;background:white;padding:50px 58px;box-shadow:0 2px 16px #22334412;overflow-wrap:anywhere}
    h1{font-size:38px;line-height:1.2;margin:0 0 14px;color:#000}h2{font-size:26px;line-height:1.3;color:#000;margin:0 0 20px}
    h3{font-size:20px;color:#000}p{margin:0 0 18px}a{color:var(--accent);text-decoration-thickness:1px;text-underline-offset:3px;overflow-wrap:anywhere}
    section{padding:30px 0;border-top:1px solid var(--line);scroll-margin-top:70px}.metadata{color:var(--muted);font-size:14px;overflow-wrap:anywhere}
    .intro{font-size:20px}.toolbar{position:sticky;top:0;z-index:3;display:flex;gap:10px;align-items:center;background:#f7f9fbf5;border-bottom:1px solid var(--line);padding:12px 18px}
    .toolbar input{font:inherit;padding:7px 10px;min-width:200px;flex:1;max-width:600px;border:1px solid #aebdc8;border-radius:4px}
    button{font:inherit;font-size:14px;padding:8px 12px;background:white;border:1px solid #aebdc8;border-radius:4px;cursor:pointer}
    nav ol{columns:2;list-style:none;padding-left:0;column-gap:40px}nav li{break-inside:avoid;font-size:15px;padding:3px 0}
    table{border-collapse:collapse;width:100%;margin:22px 0 28px;font-size:14px;line-height:1.5}th,td{border:1px solid var(--line);padding:11px 12px;vertical-align:top;overflow-wrap:anywhere}
    th{background:#e5edf3;color:#000;text-align:left;font-weight:650}tbody tr:nth-child(even){background:#f7f9fb}
    pre{white-space:pre-wrap;overflow-wrap:anywhere;tab-size:4;font:13px/1.6 ui-monospace,"SFMono-Regular",Consolas,monospace;background:#f5f7f9;padding:18px;border:1px solid var(--line);border-radius:3px}
    code{font:0.88em ui-monospace,Consolas,monospace;background:#f3f5f7;padding:1px 4px;overflow-wrap:anywhere}
    .diagram{white-space:pre;overflow-x:auto;font-size:12px;line-height:1.55}.table-scroll,.wide-table{overflow-x:auto;max-width:100%;min-width:0}.wide-table table{min-width:1200px;font-size:12px}.wide-table td{min-width:110px}
    details{margin:14px 0;border:1px solid var(--line);padding:12px 16px}summary{cursor:pointer;font-weight:600;font-size:15px;overflow-wrap:anywhere}.source{font-size:12px;max-height:800px;overflow:auto}
    .appendix>p{margin-top:14px}.search-hit{outline:3px solid #87b5d3;outline-offset:5px}li{margin-bottom:8px}
    @media(max-width:760px){.table-scroll table{min-width:560px}main{margin:0;padding:28px 18px}h1{font-size:30px}nav ol{columns:1}.toolbar{flex-wrap:wrap}.toolbar input{min-width:140px}.diagram{font-size:10px}table{font-size:12px}th,td{padding:8px}}
    @media print{body{background:white;font-size:10pt}main{max-width:none;margin:0;padding:0;box-shadow:none}.toolbar{display:none}section{break-before:auto}h2,h3,summary{break-after:avoid}pre{font-size:8pt}.source{max-height:none;overflow:visible}.wide-table{overflow:visible}.wide-table table{min-width:0;font-size:6pt}.wide-table td{min-width:0}.diagram{font-size:7pt}a{color:inherit}thead{display:table-header-group}tr{break-inside:avoid}}
    '''
    js = r'''
    const input=document.getElementById('search');
    const status=document.getElementById('search-status');
    function search(){const term=input.value.trim().toLowerCase();let count=0;document.querySelectorAll('.search-hit').forEach(e=>e.classList.remove('search-hit'));if(term.length<2){status.textContent='';return;}document.querySelectorAll('section,details.appendix').forEach(e=>{if(e.id==='appendices')return;if(e.textContent.toLowerCase().includes(term)){count++;e.classList.add('search-hit');if(e.tagName==='DETAILS')e.open=true;}});status.textContent=count+' matching sections or sources';}
    input.addEventListener('change',search);input.addEventListener('keydown',e=>{if(e.key==='Enter')search()});
    document.getElementById('expand').onclick=()=>document.querySelectorAll('details').forEach(d=>d.open=true);
    document.getElementById('collapse').onclick=()=>document.querySelectorAll('details').forEach(d=>d.open=false);
    '''
    lead = f'''<header><h1>Ari Speaker engineering and bench handover</h1><p class="intro">Complete project state for Keith and the next engineer or assistant</p><p class="metadata">Prepared 8 December 2026 • Europe/London • Personal open source prototype<br>Current stage: schematic design in progress • Bench: USB capture and playback working, double talk unclear</p><p>Use the contents to read the handover, then open the source appendices for exact records. Browser Find also works; expand sources first to make every retained source easy to inspect. The companion <strong>{NAME}-project-snapshot.zip</strong> preserves the editable design and reference files.</p></header><nav aria-label="Contents"><h2>Contents</h2><ol>{toc}<li><a href="#appendices">27 Complete source appendices</a></li></ol></nav>'''
    appendix_intro = '<section id="appendices"><h2>27 Complete source appendices</h2><p>These are exact working-file snapshots, not summaries rewritten as final decisions. They deliberately preserve dates, historical proposals, TBD fields and genuine failing reports. Where an older statement differs from the current handover, compare its date and scope. The full 190-reference BOM and 874-row physical pin map are included, along with the architectural and support candidate BOMs.</p>'
    doc='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Ari Speaker engineering and bench handover 8 December 2026</title><style>'+css+'</style></head><body><div class="toolbar"><input id="search" aria-label="Search handover" placeholder="Search handover and sources"><button id="expand">Expand all sources</button><button id="collapse">Collapse sources</button><span id="search-status" aria-live="polite"></span></div><main>'+lead+section_html+appendix_intro+''.join(appendices)+'</section><footer><p class="metadata">End of handover. Raw private recordings and credentials are deliberately excluded. Read the dated evidence and source status before continuing engineering.</p></footer></main><script>'+js+'</script></body></html>'
    # Correct a typesetting typo without changing an engineering part number.
    doc=doc.replace('T PS56838','TPS56838')
    (HERE/(NAME+'.html')).write_text(doc)
    (DOWNLOADS/(NAME+'.html')).write_text(doc)
    (HERE/'appendix-manifest.json').write_text(json.dumps(appendix_manifest,indent=2)+'\n')
    print(json.dumps({'html':str(DOWNLOADS/(NAME+'.html')),'html_bytes':len(doc.encode()),'narrative_words':len(re.findall(r'\b\w+\b',re.sub('<[^>]+>',' ',section_html))),'embedded_source_files':len(source_paths),'physical_bom_rows':sum(1 for _ in csv.DictReader((ROOT/'documentation/stage2/DRAFT_SCHEMATIC_BOM.csv').open())),'pin_map_rows_including_three_virtual_sources':sum(1 for _ in csv.DictReader((ROOT/'reports/stage2/pin-net-review.csv').open()))},indent=2))

if __name__=='__main__':
    build()
