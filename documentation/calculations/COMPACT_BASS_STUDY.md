# Compact ND105-4 bass screening

25 November 2026. Linear calculation only, not acoustic simulation of the finished enclosure, a safe rating, or physical measurement.

## Candidate and method

Working candidate: **Dayton ND105-4 + one DMA105-PR**, plus ND20FA-6 tweeter and separate radial treble geometry. Two radiators remain a comparison, not a selected extra part. Primary [ND105-4 sheet](../../references/datasheets/nd105-4.pdf) and [DMA105-PR sheet](../../references/datasheets/dma105-pr.pdf) retain original manufacturer parameters. No measured box, guide, polar response or crossover is available.

Run `scripts/compact_bass_study.py`. It calls the existing linear electromechanical model with explicit ND105-4 parameters rather than substituting DMA105-4 results. The default model outputs remain byte-identical, verified in [legacy arithmetic regression record](../../reports/calculations/compact-bass-legacy-check.json). New [results](../../reports/calculations/compact-bass-results.json) and [curves](../../reports/calculations/compact-bass-curves.csv) cover 72 combinations: 1.2/1.6/2L net, one/two PRs, 50/55/60Hz nominal PR-box tuning, and 0/55/65/75Hz fourth-order high-pass magnitude.

The applied 10Vrms sweep is nominal 25W into a 4Ω resistor, not constant 25W into a real driver. Leakage Q=10 at 60Hz is assumed. Lumped model excludes actual radiator separation, guide effects, diffraction, radiation impedance, nonlinear suspension/motor behavior, thermal compression and manufacturing tolerances. Do not use the CSV pressure column as the finished response or product SPL claim.

## Representative one-radiator cases

At calculated 55Hz PR-box tuning, with 65Hz high-pass, 10Vrms sweep over 20–500Hz:

| Net air volume | Calculated added PR mass | Driver peak | PR peak | Illustrative voltage for 80% nominal excursion bound |
| ---: | ---: | ---: | ---: | ---: |
| 1.2L | 13.49g | 3.37mm | 2.17mm | 9.49Vrms |
| 1.6L | 6.28g | 3.71mm | 2.73mm | 8.62Vrms |
| 2.0L | 1.96g | 3.97mm | 3.16mm | 8.07Vrms |

Manufacturer nominal Xmax: driver 4mm / PR 9mm. The 80% factor is a chosen screening reserve, not a manufacturer limit or demonstrated safe margin. No added-mass attachment strength or manufacturer maximum added mass was established. The tuning equation holds the driver fixed for PR-box resonance; the complete coupled system needs impedance/response verification.

The 1.2–1.6L cases merit continued placement work inside the preferred product size. This is **not** proof that the chamber fits or that bass reach meets the listening target. A high-pass above nominal tuning trades deep bass for excursion headroom. For the approved fuller bass at ordinary volume, level-dependent protection must be designed from the final response/excursion envelope; this one high-level filter is not a final EQ prescription.

Linear static sag estimate `Mms × g × Cms` is about 0.040mm, roughly 1% of nominal 4mm Xmax. This is only a screening estimate using manufacturer dynamic parameters; it does not qualify orientation, long-term creep or actual suspension behavior. Mechanical mounting and durability require physical checking.

Arithmetic sanity checks passed for parameter-derived Fs/Qes, zero-voltage behavior, linear displacement scaling and quadratic copper-loss scaling; [record](../../reports/calculations/compact-bass-sanity-checks.json). Cases requiring total PR moving mass below the bare radiator are explicitly marked infeasible by adding mass and cannot be treated as buildable tuning choices without separate evidence of removable manufacturer mass.
