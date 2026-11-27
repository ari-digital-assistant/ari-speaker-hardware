# Stage 1 sourced cost coverage

26 November 2026. **These are incomplete priced subtotals, not complete prototype prices.**

**Historical coverage:** these quantities price the26November Stage1 proposal, not the current Stage2 schematic. Stage2 adds support ICs and increases LDO/status-buffer quantities; the current build cost remainsTBD. See the draft schematic BOM.

The original all-in allowance totals remain withdrawn. A precise total cannot be obtained honestly from an incomplete architectural BOM. This report prices the evidenced parts and shows published manufacturing-fee sensitivity without guessing the missing prices.

Sources: [dated source ledger](../../reports/costs/stage1-closeout-sources.json), [machine-readable calculations](../../reports/costs/stage1-cost-coverage.json), [run log](../../reports/costs/stage1-cost-coverage.log).

## Comparable per-unit figures

| Finished units | Priced parts + bare-board proxy | Plus economic fee scenario | Plus standard fee scenario | Complete delivered cost |
| ---: | ---: | ---: | ---: | --- |
| 1 | £330.94 | £418.57 | £529.85 | TBD |
| 5 | £299.55 | £318.07 | £340.33 | TBD |
| 10 | £294.46 | £304.34 | £315.47 | TBD |
| 100 | £288.33 | £290.44 | £292.23 | TBD |

**Do not read the economic and standard columns as a complete-cost range.** Both omit required items. Economic eligibility is unproven; the standard scenario is not a guaranteed ceiling. Volume figures use observed component tiers but no assumed discount on modules, drivers, charger or cooler; sourcing gaps remain.

## One-prototype priced breakdown

| Category | Modelled GBP including assumed VAT |
| --- | ---: |
| compute module | £127.27 |
| microphone | £50.39 |
| three acoustic parts | £55.06 |
| charger and cable | £32.98 |
| passive cooler | £4.80 |
| 18 priced IC/control/filter/socket lines, including minimum buys | £27.30 |
| Bare boards:5 carrier +5 controls +5 interposer pricing proxies | £33.14 |

## Manufacturing assumptions

Fabrication uses observed JLC web-calculator prices for a100×100mm four-layer ENIG carrier and two separate60×60mm two-layer lead-free-HASL daughterboard designs. Board quantities5/10/100 were priced without uploading files, saving a cart or ordering. Normal100-carrier lead time is5–6days; expedited and inherited plugged-via observations are excluded. Actual design may require different outline, finish, layer count or process.

Assembly is a calculation from the JLC tariff updated22October2026, not an Ari quote:3design setups/stencils,20extended feeder lines for economic or40total feeder lines for standard,600SMT joints and24manual joints per complete unit, plus one hand-labor charge. Standard fixtures use published quantity bands. All counts are chosen sensitivity assumptions; real counts, paneling and service minima are unverified. X-ray, attrition, handling and other applicable charges are not included.

## Enclosure material comparator

The creator owns the A1Mini, so no new printer purchase is included. Bambu’s HF URL redirected to PETGMatte; the displayed single-roll/MSRP comparator was£12.99 per1kg refill includingVAT, versus a promotional10-roll headline£7.79 that is not used. The retained PETGMatte sheet gives1.37g/cm³. An illustrative150mm-diameter×200mm-high cylinder with3mm walls/end caps contains about375cm³ of shell before openings/internal structure: about514g or£6.68 consumed material at that comparator. This is **not a sliced Ari enclosure** or a selected material. Braces, guides, knob, supports, waste, electricity, shipping and reprints are unpriced; cash purchase may require a whole spool and an available reusable spool.

## Required costs still missing

- USB-C receptacle, ESD/TVS/fuse and remaining PD power-path/gating parts
- Precision resistors and unlisted decoupling/bulk capacitors
- Revision-specific FPC connectors, extra ribbon and other internal harness/service connectors
- Physical multipole privacy switch, independent red indicator and separate control switches
- Complete passive crossover, driver gaskets and acoustic damping
- Enclosure fasteners/inserts/feet/fabric/knob/diffusers
- Any required clock-support parts after confirmed module interface
- Assembly attrition/x-ray and actual quote conditions
- Supplier shipping, import charges, payment FX, printer electricity and reprints

A complete build estimate must additionally say whether bring-up equipment, development boards, paid independent review and labour are included. None is silently priced at zero here.
