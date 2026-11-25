# Compact all-around audio — Stage 1 screening

25 November 2026. **Research proposal, not a selected/validated acoustic system.** The creator prefers all-around sound within 200H × 150W × 150D mm and wants coherent parts selected and priced before cost-driven adjustments. No new approval question is required for this comparison.

## Current engineering direction

Advance a radial two-way concept to placement/response screening: ND105-4 bass/midrange driver plus ND20FA-6 treble driver, with dedicated sound-spreading geometry. Retain a four-tweeter arrangement as the comparison. Do not freeze amplifier, radiator, crossover or enclosure from this screen. The former front-facing pair is insufficient evidence of the new coverage target.

| Approach | Candidate drivers | Benefit | Unresolved engineering work |
| --- | --- | --- | --- |
| Radial two-way | One ND105-4 plus one ND20FA-6, each with an appropriate orientation/guide | Fewer drivers and connections; lower known driver subtotal | No guide is designed. Reflections, path length, resonances, obstruction and horizontal/elevation response must be modelled and measured. A printed cone alone is not a proven waveguide |
| Distributed treble | One ND105-4 plus four ND20FA-6 at approximately 90-degree azimuth intervals; bass orientation still to design | Direct treble radiation around the body, without one common treble diffuser | Drivers interact; off-axis roll-off and interference remain. Requires space for four apertures, wiring, protection and a verified crossover/load. No uniformity claim |

Apple's [original HomePod mini announcement](https://www.apple.com/newsroom/2020/10/apple-introduces-homepod-mini-a-powerful-smart-speaker-with-amazing-sound/) documents a custom waveguide; [second-generation HomePod specifications](https://www.apple.com/homepod-2nd-generation/specs/) document five horn-loaded tweeters. These manufacturer examples, checked 25 November 2026, establish possible approaches, not Ari performance or a requirement to copy their driver count.

## Mechanical and electrical facts

[ND105-4 manufacturer data](https://www.daytonaudio.com/product/55/nd105-4-4-aluminum-cone-midbass-driver-4-ohm): 105mm outside diameter, 67mm depth, nominal 4Ω, 4mm Xmax and 20.6cm³ swept volume. [ND20FA-6 manufacturer data](https://www.daytonaudio.com/product/60/nd20fa-6-3-4-neodymium-dome-tweeter-6-ohm): 45mm diameter, 15mm depth, nominal 6Ω and 5.2Ω DC resistance. Original manufacturer sheets are archived under `references/datasheets/`; hashes and source URLs remain in the reference inventory. Manufacturer response curves include off-axis variation; nominal frequency ranges do not establish a crossover match or all-around coverage.

[Reproducible screening output](../../reports/calculations/omni-screening.json), from `scripts/omni_screening.py`:

- Preferred rectangular bounding box: 4.5L. A 150mm-diameter, 200mm-high cylinder is only 3.534L externally. With an illustrative 3mm wall, its empty inside is 3.159L **before** drivers, electronics, chambers, structure and acoustic guides. Shape/wall thickness remain proposals. Earlier 4L net acoustic studies cannot fit this cylindrical envelope; even smaller net volumes need placement evidence.
- Within the illustrative 144mm inside diameter, a square board has at most 101.8mm side before mount/connector clearances. Do not assume a 130mm-square carrier fits. No board outline is frozen.
- Four identical 6Ω tweeters wired as two series pairs in parallel give nominal 6Ω and DC resistance 5.2Ω. This is arithmetic, not crossover impedance analysis. Four in parallel would instead be nominal 1.5Ω and is not the proposed network.
- Keep the [TAS5805M Rev D](../../references/datasheets/tas5805m.pdf) load gate: §6.3 lists nominal minimum 6Ω BTL / 4Ω PBTL, subject to the stated output-current conditions. A 4Ω bass driver plus a frequency-selective treble branch is not automatically an acceptable 4Ω system. Analyse the full complex crossover load/current before selecting the amplifier or output filter. Neither speaker terminal is grounded.

## Sourcing snapshot, not a complete cost

SoundImports pages checked 25 November 2026:

| Candidate item | Displayed EUR price | Availability indication |
| --- | ---: | --- |
| [ND105-4](https://www.soundimports.eu/en/dayton-audio-nd105-4.html) | €36.45 (€30.12 ex displayed tax) | Out of stock; 10+ expected 11 December 2026 |
| [ND20FA-6](https://www.soundimports.eu/en/dayton-audio-nd20fa-6.html) | €14.95 (€12.36 ex displayed tax) | 10+ in stock |

Arithmetic driver-only subtotals: radial candidate €51.40; distributed candidate €96.25; difference €44.85. UK destination tax, conversion, delivery and checkout availability are unverified. Neither subtotal includes guides/enclosure, radiators/ports, crossover, amplifier, PCB/assembly or other electronics. **These are not complete prototype costs, spending approvals or a decision to add four tweeters.**

## Work needed to settle the candidate

1. Establish a dimensional placement study for bass chamber, any radiator/port, electronics/cooling, microphones/controls and the acoustic guide or tweeter apertures. Evaluate driver sag if vertically mounted; do not infer suitability from nominal depth.
2. Recalculate ND105-4 bass response, excursion and radiator/port needs in the actual remaining volume; do not reuse DMA105-4 results as ND105-4 validation. Include agreed volume-dependent bass limiting and manufacturing tolerances.
3. Compare horizontal response/interference and crossover suitability. Extend the screening to another compact driver if either candidate fails; do not enlarge the agreed envelope silently.
4. Select the complete amplifier/crossover architecture. All sources and dynamic protection must remain represented in the AEC reference. A static linear crossover after a common reference can be represented by the acoustic path, but actual delay, convergence, branch nonlinearities and channel routing need explicit validation. Do not send only the low-passed woofer signal as the reference for a system also playing treble.
5. Price the coherent candidate and full prototype, then discuss concrete compromises. Physical polar-response, distortion, listening and AEC tests remain required before performance acceptance.

Updated bass calculations: [compact ND105-4 study](../calculations/COMPACT_BASS_STUDY.md). The 1.2–1.6L net cases are working placement candidates, not proven enclosure/response designs.
