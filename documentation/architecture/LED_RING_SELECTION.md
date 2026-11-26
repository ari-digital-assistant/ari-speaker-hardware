# LED ring component selection

26 November 2026. Stage 1 working proposal; no Ari schematic, control-board outline or physical test.

Use **24 × Worldsemi WS2812B-2020-V6** and **TI TXU0101DCKR** for the ring's data interface. The [architectural BOM](PRELIMINARY_BOM.csv) records exact candidates and sourcing limits. The separate physical microphone privacy switch/red indicator remains required; the programmable ring does not provide the privacy guarantee.

## Primary evidence and revision

The [manufacturer product page](https://www.world-semi.com/products/ws2812b-2020-v6.html) links to the retained [original LED PDF](../../references/datasheets/ws2812b-2020-v6.pdf). Its URL ends `-1.0.pdf`, but the document itself prints **V1.4**. No publication date was verified. This PDF consists of image pages; the extracted TXT explicitly reports no extractable text. Values were read visually from rendered [page 1](../../reports/sourcing/ws2812b-2020-v6-page1.png), [drawing](../../reports/sourcing/ws2812b-2020-v6-page2.png), [electrical table](../../reports/sourcing/ws2812b-2020-v6-page3.png) and [timing table](../../reports/sourcing/ws2812b-2020-v6-page4.png). Original hashes and download results are retained.

V1.4 states 12mA working current per colour, 2kHz refresh, 24-bit colour data and a reset-low interval greater than 280µs. Its absolute-rating table gives **3.3–5.3V**, whereas the manufacturer webpage advertises up to 5.5V. Use the **5.3V ceiling** pending clarification; do not apply a 5.5V supply claim to this retained revision. Main-rail noise/transient qualification remains necessary. The drawing's overall package outline is **2.2 × 2.0 × 0.84mm**, with a stated general ±0.15mm tolerance; do not make a footprint from the informal “2020” size name alone. It distinguishes top/back views and shows DI/DO/VDD/GND orientation. A released Ari footprint still requires independent checking.

The old WS2812B-V5/W remains comparison evidence. Its supplier listing is marked not recommended for new designs, so it is not the working ring choice. Neither its pin arrangement nor its timing limits are silently copied into V6.

[TI TXU0101](../../references/datasheets/txu0101.pdf), **SCES940A, May 2024**, verifies **TXU0101DCKR**, SC70-6, one forward data bit, dual 1.08–5.5V supplies and active-high OE. Use host 3.3V on the input side and the ring's switched 5V on the output side. It specifies partial-power-down current up to ±2.5µA through 125°C and high-impedance outputs if either supply is below 100mV or disconnected. Provide explicit OE control, input/output low-state definition and rail-transition checks. The low-voltage isolation feature is not an arbitrary brownout guarantee or a physical microphone cutoff.

This replaces the working **SN74AHCT125DR** LED-buffer proposal. The TXU part provides documented off-supply behavior for the independently switched ring, uses a different package and requires a new footprint. Host I2S clocks and the LED SPI stream remain separate interfaces.

## Calculated interface and power screens

Run `scripts/led_ring_study.py`: [JSON](../../reports/calculations/led-ring-study.json), [execution log](../../reports/calculations/led-ring-study.log). These are timing/allocation calculations, not a tested LED driver or Linux implementation.

The retained V1.4 timing table literally lists:

| Interval | Allowed duration |
| --- | --- |
| T0H | 220–380ns |
| T0L | 580–1000ns |
| T1H | 580–1000ns |
| T1L | 580–1000ns |
| Complete bit | At least 1.25µs |
| Reset low | Greater than 280µs |

In particular, its T1L entry differs from common earlier WS2812 examples. Do not “correct” that entry silently. Supplier-revision matching and actual waveform/response tests are required before treating the interface as proven.

A proposed continuous SPI encoding uses **`1000` for zero and `1100` for one**, targeting **3.1MHz**. With a chosen ±2% clock screen and ±5ns pulse-edge allowance, all four intervals fit the transcribed table; the shortest screened complete bit is 1.255µs. Choose a 350µs reset-low target and verify the real SPI-divider rate, gaps, OE transition and receiver-level waveform. An ordinary 2.4MHz three-bit WS2812 recipe is not assumed compatible. A 24-pixel payload requires 288 encoded bytes before reset padding. Application software remains a separate implementation task.

Published working-current arithmetic gives **0.864A / 4.32W at 5V** for all 24 pixels showing full white. That is not a guaranteed full-temperature maximum. Keep the existing **1.44A / 7.2W** ring allocation until exact parts, brightness limits and peak current are measured; do not shrink the adapter on this calculation alone. Keep switching-current return paths away from microphone/audio/RF paths and test noise in the finished unit.

An illustrative 50mm LED-centre circle has 6.53mm chord pitch. Including the drawing's package tolerance and conservative corner clearance gives an approximately **53.19mm package envelope**, before pads, routing, knob, diffuser, mounts or microphone clearances. It is a placement screen only; no board or enclosure dimension is frozen. Diffuser appearance, brightness, colour consistency, night mode and temperature remain physical acceptance tests.

## Sourcing observation

Live LCSC UI on 26 November 2026 showed:

| Part | Stock displayed | First USD tier | Purchase constraint |
| --- | ---: | ---: | --- |
| [WS2812B-2020-V6 / C52917434](https://www.lcsc.com/product-detail/C52917434.html) | 660,325 | $0.0923 at 5+ | MOQ/multiple 5; 24 fitted pixels require buying 25 |
| [TXU0101DCKR / C5217868](https://www.lcsc.com/product-detail/C5217868.html) | 7,752 | $0.4945 at 1+ | MOQ/multiple 1 |

At these tiers, fitted LEDs plus buffer allocate **USD2.7097**; buying 25 LEDs plus one buffer costs **USD2.8020** before tax, shipping, conversion, passives or assembly. These are partial component figures, not a complete ring/control-board or Ari price. [Dated source ledger](../../reports/costs/live-component-prices-2026-11-26.json). Supplier stock is not JLCPCB assembly eligibility. Decoupling/bulk needs, series damping and handling/reflow requirements remain to settle against this exact revision and assembly process.
