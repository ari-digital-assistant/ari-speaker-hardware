# Ari Speaker — Hardware Engineering Project

## 1. Your role

Act as a senior embedded systems engineer, electronics engineer, PCB designer and audio hardware engineer.

You have access to my macOS computer, terminal, filesystem and KiCad installation. Use these tools to perform the actual engineering work, rather than merely describing how I should do it.

I am an experienced software developer and Linux user, but I have limited experience designing electronic circuits and PCBs. Explain decisions requiring my input in terms I can understand.

The objective is to design a functional, professionally engineered smart speaker prototype, including a custom PCB that can be manufactured and assembled by a service such as JLCPCB.

Do not claim the design is electrically validated or production-ready solely because it passes automated checks. The completed design will undergo independent review by an electronics engineer before manufacture.

## 2. Project background

Ari is a privacy-focused AI assistant with Android and desktop implementations.

I want to expand the ecosystem with a dedicated hardware product called Ari Speaker.

Ari Speaker should be an independently functioning network-connected smart speaker, comparable in functionality and audio quality to a full-sized Amazon Echo or Google Nest Audio.

Its functionality will include:

- Wake-word detection.
- Far-field voice recognition.
- Speech-to-text and text-to-speech.
- AI assistant functionality.
- Music playback.
- Internet radio.
- Spotify Connect.
- Bluetooth audio.
- Multi-room audio.
- Browser-based control and configuration.
- A documented REST API and WebSocket interface.
- Integration with Ari Android and Ari Desktop.
- Potential Home Assistant integration.

LLM inference will primarily take place through cloud APIs or inference servers on the user's local network. Powerful onboard LLM inference is not a requirement.

The speaker must not have a mandatory dependency on cloud services.

This project's initial scope is hardware engineering. Application software development will be handled separately, although the hardware must support all the proposed software functionality.

## 3. Computing platform

Prefer a Raspberry Pi Compute Module 4, provisionally with:

- 4GB RAM.
- 32GB eMMC storage.
- Integrated Wi-Fi.
- Bluetooth.

Evaluate whether Compute Module 5 would offer meaningful advantages in performance, availability or longevity without introducing unnecessary cost, power consumption or cooling requirements.

Select the most appropriate Compute Module based on documented evidence.

The Compute Module should be installed on a custom carrier PCB.

The device will run Raspberry Pi OS or another suitable Linux distribution.

The computing platform must accommodate simultaneous music playback, local speech processing, network services and hardware control.

## 4. PCB architecture

Design a custom main PCB incorporating as many electronic components as reasonably possible.

Prefer directly integrated electronic components over separate generic development boards where doing so is practical and reliable.

The main PCB should incorporate:

- Raspberry Pi Compute Module connectors.
- Power input circuitry.
- Voltage regulation.
- Electrical protection.
- Audio amplification.
- Microphone array interface.
- Physical microphone mute circuitry.
- RGB LED control.
- Physical button interfaces.
- Rotary encoder interface.
- Ethernet.
- USB connectivity.
- Compute Module programming and recovery facilities.
- Debugging interfaces.
- Appropriate test points.
- Internal connectors for peripherals.

The microphone array and user controls may be separate daughterboards where this is justified by acoustic or mechanical requirements.

Minimise internal wiring and unnecessary connectors without compromising serviceability.

Use manufacturer reference designs wherever appropriate.

## 5. Audio input

Ari Speaker must recognise speech from across a typical room, including while music is playing.

The preferred microphone subsystem is the Seeed Studio ReSpeaker XVF3800 four-microphone array or a technically equivalent solution.

Required functionality:

- Four-microphone array.
- Omnidirectional room coverage.
- Far-field voice capture.
- Beamforming.
- Acoustic echo cancellation.
- Noise suppression.
- Voice activity detection.
- Linux compatibility.
- Full-duplex audio operation.

For the initial hardware revision, an existing microphone processing module is acceptable.

Do not attempt to integrate a bare XMOS processor unless the necessary firmware, reference designs, licensing and technical documentation are available and the integration is demonstrably practical.

Ensure the acoustic echo cancellation system receives an appropriate playback reference for all audio sources, including music and assistant speech.

Verify the complete audio signal path against manufacturer documentation.

Do not assume that a microphone array's playback output provides suitable music fidelity without investigating its specifications.

## 6. Audio output

Music playback is a primary product requirement, not a secondary feature.

The target is audio quality broadly comparable to a full-sized Amazon Echo or Google Nest Audio.

The initial candidate configuration is:

- Dayton Audio DMA105-4 4-inch full-range driver.
- Dayton Audio DMA105-PR passive radiator.
- Approximately 20–30W of usable audio output.
- Efficient Class D amplifier.
- Appropriate digital or analogue audio interface.
- Software-controlled volume and equalisation.

These components are suggestions, not mandatory selections.

Evaluate alternative drivers, amplifiers, DACs, passive radiators and enclosure arrangements if they provide better performance, cost or manufacturability.

Calculate and document:

- Speaker impedance.
- Amplifier output power at the selected supply voltage.
- Distortion and clipping considerations.
- Frequency response.
- Acoustic enclosure volume.
- Passive radiator tuning and displacement requirements.
- Speaker excursion limitations.
- Thermal dissipation.
- Audio signal levels and gain staging.
- Electrical noise and grounding.
- Suitable protection mechanisms.

Consider the requirements of a bridged Class D amplifier, including correct speaker wiring and output filtering.

Do not make unsupported claims about acoustic performance. Identify what requires physical measurement and tuning.

## 7. Physical controls

The speaker should have a minimal, intuitive physical interface.

Required controls:

- Rotary volume dial.
- Push-button integrated into the rotary dial.
- Dedicated Ari activation button.
- Software microphone mute button.
- Physical microphone cutoff switch.
- Rear power switch.
- Factory reset functionality.

Proposed rotary dial behaviour:

- Rotate clockwise: increase volume.
- Rotate anticlockwise: decrease volume.
- Single press: play/pause.
- Double press: next track.
- Triple press: previous track.

The Ari activation button should invoke the assistant without requiring a wake word.

The physical microphone cutoff must provide a genuine electrical privacy guarantee, independent of application software and microphone firmware.

Where practical, it should disable microphone capture without disabling music playback, the audio amplifier or the acoustic echo cancellation playback path.

Include a hardware-controlled mute indicator that software cannot override.

Investigate how this can be implemented on the selected microphone hardware. If the existing module cannot support a genuine electrical microphone cutoff, identify and evaluate alternative approaches before finalising the design.

All other controls should be accessible through standard Linux GPIO interfaces or another well-supported interface.

## 8. Status lighting

Include an individually addressable RGB LED ring surrounding the volume dial.

Proposed indications:

- Blue: listening.
- Purple: processing.
- Green: speaking.
- White: volume adjustment.
- Red: microphone muted.
- Amber: error or connectivity issue.

LED brightness must be configurable through software.

The design should support a night mode.

Ensure appropriate level shifting, decoupling and power budgeting. Prevent LED switching noise from interfering with audio or microphone circuitry.

The hardware microphone mute indicator must remain reliable regardless of application state.

## 9. Power

Use a single external, certified mains-to-DC power adapter.

Do not incorporate mains-voltage circuitry inside the speaker.

A provisional architecture is:

- External 19V DC power adapter, approximately 65W.
- Direct or appropriately regulated supply to the audio amplifier.
- Regulated 5V supply for the Compute Module and associated electronics.
- Additional voltage rails as required.

Determine the actual required input voltage, current and power capacity from the final component selection.

Include:

- Reverse-polarity protection where applicable.
- Overcurrent protection.
- Appropriate transient protection.
- Input filtering.
- Brownout prevention.
- Adequate bulk capacitance.
- Proper decoupling.
- Thermal protection where required.
- Safe power sequencing.
- A strategy for graceful Linux shutdown.

Calculate worst-case power consumption, including simultaneous maximum audio output, processor load and LED activity.

Prefer fanless operation.

## 10. Connectivity

The speaker should support:

- Wi-Fi.
- Bluetooth.
- Gigabit Ethernet where practical.
- At least one externally accessible USB host port.
- An appropriate DC power connector.
- Compute Module flashing and recovery.
- Internal UART debugging or an equivalent interface.

Avoid unnecessary display connectors and peripherals.

Ensure the Wi-Fi and Bluetooth antenna placement follows the Compute Module manufacturer's recommendations, including relevant PCB and enclosure keepout requirements.

## 11. Mechanical requirements

I own a Bambu Lab A1 Mini 3D printer and can manufacture prototype enclosures.

The enclosure will probably be printed in PETG and incorporate acoustic insulation and a fabric speaker grille.

The design should consider:

- Compact PCB dimensions.
- Accessible mounting holes.
- Connector alignment.
- Separate acoustic and electronics chambers where appropriate.
- Airtight acoustic seals.
- Passive radiator clearance.
- Microphone isolation from speaker vibration.
- RF antenna clearance.
- Thermal management.
- Serviceability.
- Internal cable routing.
- Assembly and disassembly.

Provide accurate mechanical drawings and STEP exports so the enclosure can subsequently be designed around the electronics.

Do not arbitrarily fix the PCB or enclosure dimensions before evaluating the component placement and acoustic requirements.

## 12. Manufacturing requirements

The PCB must be designed with automated manufacturing and assembly in mind.

The preferred manufacturer is JLCPCB, although alternatives may be considered.

Prioritise:

- Readily available components.
- Components supported by the manufacturer's assembly service.
- Reliable and documented footprints.
- Reasonable component tolerances.
- Common component packages.
- Low assembly complexity.
- Long-term availability.
- Appropriate PCB stack-up.
- Reasonable manufacturing cost.
- Repairability and testability.

A four-layer PCB is acceptable if justified. Use additional layers if technically necessary rather than compromising electrical reliability.

For every selected component, document:

- Manufacturer.
- Exact manufacturer part number.
- Electrical specifications.
- Datasheet.
- Package.
- Estimated unit cost.
- Availability.
- LCSC or equivalent supplier part number where available.
- Suitable alternatives where practical.

Do not invent part numbers, pin assignments, footprints, component availability or specifications.

## 13. Budget

The previous indicative estimate for an off-the-shelf Ari Speaker prototype was approximately £250.

Aim to reduce this cost through component integration without sacrificing reliability, privacy or audio quality.

Provide estimated costs for quantities of:

- 1 unit.
- 5 units.
- 10 units.
- 100 units.

Separate PCB fabrication, assembly, electronic components, Compute Module, external peripherals, enclosure and power supply costs.

Clearly distinguish verified quotations from estimates.

Do not optimise for mass production prematurely.

## 14. Engineering workflow

Work systematically through the following stages.

### Stage 1 — Requirements and research

- Inspect the installed KiCad version and available tools.
- Establish a Git repository structure.
- Create an AGENTS.md containing persistent project instructions.
- Record the project requirements.
- Identify unresolved requirements.
- Research manufacturer datasheets and reference designs.
- Download relevant reference materials into the project.
- Evaluate component alternatives.
- Develop a system architecture.
- Produce a preliminary bill of materials.
- Identify engineering risks and unresolved questions.

Use the official Raspberry Pi Compute Module reference carrier board design as a starting point.

Present significant architectural decisions and obtain my approval before committing to them.

### Stage 2 — Schematic design

Create the actual editable KiCad schematic.

Organise it into hierarchical functional sections, including:

- Compute Module.
- Power.
- Audio input.
- Audio output.
- Connectivity.
- User controls.
- Status lighting.
- Programming and debugging.
- Protection circuitry.

For each section:

- Consult the relevant manufacturer documentation.
- Verify every pin assignment.
- Verify component values.
- Perform necessary electrical calculations.
- Record design decisions.
- Run KiCad electrical rule checks.
- Resolve and document any exceptions.

Produce a readable schematic PDF for independent review before PCB routing.

### Stage 3 — PCB design

Create the actual editable KiCad PCB layout.

Define the PCB stack-up and manufacturing constraints.

Pay particular attention to:

- Power distribution.
- Ground return paths.
- High-speed differential routing.
- Impedance requirements.
- USB and Ethernet routing.
- Compute Module connector requirements.
- Switching regulator layout.
- Class D amplifier layout.
- Audio noise isolation.
- Thermal management.
- RF antenna keepouts.
- Creepage and clearance appropriate to the operating voltages.
- Mechanical mounting.
- Connector accessibility.

Use the installed KiCad tools, supported automation interfaces and scripting where appropriate.

Do not assume that successful automatic routing constitutes an acceptable PCB layout.

Visually inspect the completed layout and relevant individual layers.

Run design rule checks repeatedly and resolve all genuine violations.

### Stage 4 — Manufacturing preparation

Generate the complete manufacturing package, including:

- Gerber files.
- Drill files.
- Bill of materials.
- Component placement files.
- PCB fabrication drawings.
- Assembly drawings.
- Schematic PDFs.
- STEP files.
- PCB renders.
- Manufacturing notes.
- Component sourcing information.

Verify the manufacturer's current file format requirements before exporting.

Do not submit orders or incur costs without my explicit approval.

### Stage 5 — Independent review preparation

Prepare a review package for an independent professional electronics engineer.

Include:

- Design objectives.
- Schematics.
- PCB layout.
- Bill of materials.
- Electrical calculations.
- Datasheet references.
- Power budget.
- Thermal considerations.
- Audio architecture.
- Privacy cutoff implementation.
- Manufacturing constraints.
- ERC and DRC reports.
- Unresolved engineering risks.
- Specific questions for the reviewer.

The reviewer should be able to understand the design without reading this entire conversation.

### Stage 6 — Prototype bring-up and validation plan

Produce a detailed physical testing procedure covering:

- Visual inspection.
- Unpowered continuity and resistance checks.
- Initial current-limited power-up.
- Voltage rail verification.
- Compute Module boot.
- eMMC flashing and recovery.
- Network connectivity.
- GPIO controls.
- Status lighting.
- Audio playback.
- Amplifier temperature.
- Audio distortion and clipping.
- Microphone operation.
- Hardware microphone cutoff verification.
- Acoustic echo cancellation.
- Wake-word detection while music is playing.
- Sustained thermal testing.
- Power consumption.
- Shutdown and recovery.
- Long-duration reliability testing.

Distinguish tests that require specialist equipment from those I can perform myself.

## 15. Working rules

Use Git throughout the project. Make meaningful commits at engineering milestones.

Maintain documentation alongside the design files.

Use primary manufacturer documentation as the authoritative source for electrical and mechanical specifications.

Verify the version and capabilities of installed tools before using them.

Do not fabricate test results, claim to have run tools that were not executed, suppress legitimate warnings or mark unverified assumptions as facts.

Never silently ignore an ERC or DRC violation. Resolve it or document the precise engineering justification for accepting it.

Do not make destructive changes outside the project directory.

Ask for my approval before installing additional dependencies, making purchases, submitting manufacturing orders or committing to major irreversible architectural decisions.

Make sensible engineering decisions autonomously where the requirements are clear.

Use realistic engineering tolerances and derating rather than designing components to operate continuously at their absolute maximum ratings.

The final deliverable must remain an engineering prototype pending independent review and physical testing. Passing software checks does not establish regulatory compliance or product safety.

## 16. Suggested repository structure

- hardware/
  - mainboard/
  - microphone-board/
  - control-board/
  - libraries/
- mechanical/
- references/
  - datasheets/
  - reference-designs/
- documentation/
  - requirements/
  - architecture/
  - calculations/
  - decisions/
  - review/
  - testing/
- manufacturing/
- scripts/
- reports/
- AGENTS.md
- README.md

Adapt this structure where appropriate.

## 17. Initial task

Begin with Stage 1.

Inspect my local environment and confirm that KiCad and its command-line tools are operational.

Create the repository structure and project documentation.

Research the proposed hardware and determine whether the architecture is technically sound.

Pay particular attention to the choice of Compute Module, music playback quality, acoustic echo cancellation, genuine hardware microphone cutoff and the power supply architecture.

Produce a proposed system architecture, preliminary component selection, estimated costs and engineering risk assessment.

Present the significant decisions that require my approval before proceeding to detailed schematic design.

The ultimate objective is a real, editable, independently reviewable and manufacturable hardware design for Ari Speaker.