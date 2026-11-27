# Reference material and provenance

Retrieved/reviewed 25 November 2026. Primary manufacturer material is authoritative for electrical/mechanical claims; supplier pages provide only sourcing evidence. Downloaded bytes and derived text are inventoried in [inventory.json](inventory.json), with original source URLs/publishers in [sources.json](sources.json). Run `/usr/bin/python3 scripts/reference_inventory.py` from the repository root to verify hashes and the byte-identical official CM4IO extraction. `--record` explicitly refreshes the expected hashes and should only follow a reviewed source update.

## Core sources

| Source | Local artifact | Revision / evidence route |
| --- | --- | --- |
| [Raspberry Pi CM4 datasheet](https://datasheets.raspberrypi.com/cm4/cm4-datasheet.pdf) | [PDF](datasheets/cm4.pdf), extracted TXT | Release 4, build 30 June 2026; interfaces §2, mechanics/RF §3.1, rails/pins §4, power §5 |
| [Official CM4IO KiCad](https://datasheets.raspberrypi.com/cm4io/CM4IO-KiCAD.zip) | [Archive](reference-designs/cm4io.zip), `cm4io-upstream/` | CM4IOv5 filenames, original README/libraries/footprints/models/Gerbers preserved; extracted contents checked against ZIP |
| [CM4IO datasheet](https://datasheets.raspberrypi.com/cm4io/cm4io-datasheet.pdf) | [PDF](datasheets/cm4io.pdf) | 15-page carrier/reference schematic document |
| [CM4 STEP](https://datasheets.raspberrypi.com/cm4/CM4-step.zip) | [ZIP](reference-designs/cm4-step.zip) | Original model archive; version/variant match must be checked before enclosure release |
| [CM5 datasheet](https://datasheets.raspberrypi.com/cm5/cm5-datasheet.pdf) | [PDF](datasheets/cm5.pdf) | Release 4, build 19 November 2026; compatibility, interfaces, power and pin differences |
| [CM4 product](https://www.raspberrypi.com/products/compute-module-4/) / [CM5 product](https://www.raspberrypi.com/products/compute-module-5/) | Web reviewed; key claims in architecture | Published lifecycle minimums January 2034 / January 2036; not a stock guarantee |
| [Seeed original XVF3800](https://wiki.seeedstudio.com/respeaker_xvf3800_introduction/) | [HTML](web/respeaker-original.html) | Board overview/GPIO/modes/resources; Wiki firmware section behind pinned repository |
| [Seeed Flex](https://wiki.seeedstudio.com/respeaker_flex_introduction/) | [HTML](web/respeaker-flex.html) | Split array/core; published FPC table and mechanical links; exact schematic/MCLK still required |
| [Flex firmware pinned README](https://github.com/respeaker/reSpeaker_Flex/blob/99a5047129c158beb655daf5f38b325ebef0974a/xmos_firmwares/README.md) | [README](reference-designs/flex-firmware-readme.md), tree JSON | Commit `99a5047129c158beb655daf5f38b325ebef0974a`; current README v1.0.4, I2S slave 48k circular binary path present in tree |
| [Original board pinned firmware](https://github.com/respeaker/reSpeaker_XVF3800_USB_4MIC_ARRAY/tree/c410f94ba366ebb7eab0db27d8f309b072d8a203) | `seeed-*-readme.md`, tree JSON | Commit `c410f94ba366ebb7eab0db27d8f309b072d8a203`; USB v2.1.1, I2S 48k master / 16k slave; writable mute documentation |
| [XMOS audio pipeline v3.2.1](https://www.xmos.com/documentation/XM-014888-PC/html/modules/fwk_xvf/doc/datasheet/03_audio_pipeline.html) | [HTML](web/xmos-pipeline.html), TXT | I2S/USB modes and rates, internal speech processing, mono left AEC reference, delay parameters |
| [TI TAS5805M datasheet](https://www.ti.com/lit/ds/symlink/tas5805m.pdf) | [PDF](datasheets/tas5805m.pdf) | SLASEH5D, Rev D; recommended conditions/electrical performance, gain §7.3.8.1, PBTL §7.4.2, power sequencing §7.6, LC §8.1 |
| [TI amplifier EVM guide](https://www.ti.com/lit/pdf/slou510) | [PDF](reference-designs/tas5805m-evm-guide.pdf) | Manufacturer reference/evaluation schematic, BOM/layout; not the Ari design |
| [Linux TAS5805M source](https://github.com/torvalds/linux/blob/4dd10fbbeb9c33709edc89916e19c03c780a0751/sound/soc/codecs/tas5805m.c) | [Source](reference-designs/linux-tas5805m.c), source metadata JSON | Pinned commit `4dd10fbbeb9c33709edc89916e19c03c780a0751`; inspected for integration evidence, not compiled or tested |
| [TI TPS5683x family](https://www.ti.com/lit/ds/symlink/tps56837.pdf) | [PDF](datasheets/tps56837.pdf) | File name uses TPS56837; contents also cover proposed TPS56838 FCCM and TPS56836 OOA |
| [TI TPS2663x](https://www.ti.com/lit/ds/symlink/tps2663.pdf) | [PDF](datasheets/tps2663.pdf) | SLVSE94G, June 2024; variant OVP behavior, external reverse FET, SOA/inrush/current limits |
| [TI TMUX1574](https://www.ti.com/lit/ds/symlink/tmux1574.pdf) | [PDF](datasheets/tmux1574.pdf) | Candidate signal isolation; recommended limits and powered-off protection, not a privacy proof |
| [TI SN74AHCT125](https://www.ti.com/lit/ds/symlink/sn74ahct125.pdf) | [PDF](datasheets/sn74ahct125.pdf) | SCLS264R, Feb 2024; 5V supply and TTL input levels, OE/unused inputs |
| [TI TPS22919](https://www.ti.com/lit/ds/symlink/tps22919.pdf) | [PDF](datasheets/tps22919.pdf) | Load-switch comparison, not selected as the sole privacy boundary |
| [Microchip USB251xB](https://ww1.microchip.com/downloads/aemDocuments/documents/UNG/ProductDocuments/DataSheets/USB251xB-xBi-Data-Sheet-DS00001692.pdf) | [PDF](datasheets/usb2514b.pdf) | Hub family document, 57 pages; exact order suffix/straps still to select |
| [MEAN WELL GST90A](https://www.meanwell.com/Upload/PDF/GST90A/GST90A-SPEC.PDF) | [PDF](datasheets/meanwell-gst90a.pdf) | 19V/4.74A/90W model, tolerance, derating and plug drawings |
| [Bourns PEC11R](https://www.bourns.com/docs/product-datasheets/pec11r.pdf) | [PDF](datasheets/bourns-pec11r.pdf) | Exact encoder ordering pattern, switch/mechanical/electrical ratings |
| [Worldsemi comparison LED sheet](https://www.world-semi.com/web/userfiles/productfile/WS2812B_V5WDatasheet_V6.1_EN.pdf) | [PDF](datasheets/ws2812b-v5w.pdf) | V5/W comparison only; current V6 naming/upgrade notice means final LED revision/source must be confirmed |

Dayton Audio original PDFs are locally retained for [DMA105-4](datasheets/dma105-4.pdf), [DMA105-PR](datasheets/dma105-pr.pdf), [ND105-4](datasheets/nd105-4.pdf), [ND140-4](datasheets/nd140-4.pdf) and [ND20FA-6](datasheets/nd20fa-6.pdf). Original manufacturer-hosted `daytonaudio.vortxhosting.com` URLs are in the source catalogue. The `www.daytonaudio.com/images/...` endpoints initially returned HTML rather than PDFs; those invalid responses were replaced with the actual PDFs linked from manufacturer resources and checked for PDF signatures. The ND140-4 PDF/product-page Bl discrepancy is recorded in the calculations document.

Manufacturer STEP/DXF sources for the original microphone board and Flex core/circular array are in `reference-designs/`. Source variant/orientation and dimensions must be checked before reliance. They are not new Ari mechanical drawings.

## Manufacturing and sourcing evidence

JLCPCB [BOM](https://jlcpcb.com/help/article/bill-of-materials-for-pcb-assembly), [CPL](https://jlcpcb.com/help/article/pick-place-file-for-pcb-assembly) and [assembly capabilities](https://jlcpcb.com/capabilities/pcb-assembly-capabilities) are archived as HTML/TXT. Stack-up/impedance research: [JLC impedance page](https://jlcpcb.com/impedance). Recheck at final export/order, not just this research date.

Confirmed supplier catalogue identities: [LCSC C478472 / TAS5805MPWPR](https://www.lcsc.com/product-detail/C478472.html), [LCSC C143790 / PEC11R-4215F-S0024](https://www.lcsc.com/product-detail/C143790.html). They do not establish JLC assembly stock or final eligibility. Dynamic UK CM4/CM5 pages were inspected but did not yield a reliable exact-SKU price/stock reading; their endpoints returned timeouts/rate limits or non-specific content. Do not use search snippets as a verified quotation. See the [cost estimate](../documentation/calculations/COST_ESTIMATE.md).

## Gaps and retrieval limits

- Exact Flex electrical schematic, connector drawing/mating FPC orientation, MEMS MPN and MCLK routing are not available in the inspected material. Generic XMOS chip pinout is not a module pinout.
- Some XMOS PDF/interface/pinout URLs returned HTTP 406. The full pipeline HTML was successfully archived via its public URL; other interface details require source retrieval/supplier confirmation before circuit design.
- [Analog Devices LTC2954 product](https://www.analog.com/en/products/ltc2954.html) and [Rev B PDF](https://www.analog.com/media/en/technical-documentation/data-sheets/2954fb.pdf) were read through web access. Direct local PDF download timed out; no local copy is claimed. Exact suffix remains a candidate choice, not a finalized component.
- Proprietary TI PurePath configuration tool access, final DSP flow/blob and OS-specific driver behavior are not established merely by downloading an EVM guide/upstream Linux file.
- Hirose [exact socket page](https://www.hirose.com/en/product/p/CL0684-4033-4-51), specification sheet and 2D drawing were read through web access; direct local PDF downloads returned HTTP 403. The specification lists 0.3A/contact and a 250°C maximum reflow profile; electrical/current and JLC process compatibility are open gates, recorded in the power/risk documents. No local copy is claimed.
- No microphone firmware binary was downloaded, flashed or executed; the pinned repository tree/README establish file identity and published mode, not runtime verification or rights for a custom XMOS design.

Full PDFs/archives retain manufacturer notices; read source licenses and model terms before redistribution. Extracted TXT files are research aids generated by existing macOS PDFKit; layout, diagrams, tables and OCR/extraction ambiguities must be checked against the original PDF. PDFKit logged a generic CoreGraphics parse warning on some extraction runs; no warning was suppressed and none of the originals were modified. Do not copy text-extraction column order into circuit values without checking the source table.

## CM5 continuation sources — 25 November 2026

Official CM5IO revision 2 archive and original extraction are now retained under `reference-designs/cm5io-downloaded.zip` and `cm5io-upstream/`; source and hashes are inventoried. Its README specifies KiCad 9. See the [CM5 carrier review](../documentation/architecture/CM5_POWER_AND_CONTROL.md) for exact socket, native power-button findings, successful reference PDF export and restored upstream local-state side effect. No Ari schematic or new ERC/DRC validation is implied.

[TI SN74LVC1G17](https://www.ti.com/lit/ds/symlink/sn74lvc1g17.pdf): [original PDF](datasheets/sn74lvc1g17.pdf) and extracted text retained, SCES351Y revised October 2025. Candidate powered-off-safe one-way privacy sensing; circuit/source still to verify. PDFKit logged a generic CoreGraphics parse warning; original PDF is unchanged.

## Power support continuation — 25 November 2026

Retained originals and PDFKit text: [Coilcraft XAL7070](datasheets/coilcraft-xal7070.pdf), Document 856 revised 25 February 2026; [TI CSD19537Q3](datasheets/csd19537q3.pdf), SLPS549B revised November 2022; [onsemi BSS138LT1](datasheets/onsemi-bss138lt1.pdf), BSS138LT1/D Rev 15 September 2026. Source URLs and hashes are in the catalogues. [Retrieval record](../reports/sourcing/power-source-retrieval.json) includes the unsuccessful direct Murata PDF response; no local Murata PDF is claimed. Nexperia BSS138P was web-reviewed but is not selected: the manufacturer marks it Not for Design In.

The retained TI buck Table 7-2 and eFuse Figure 9-2 were rendered with installed PDFKit and visually checked: [table](../reports/sourcing/buck-component-table.png), [figure](../reports/sourcing/efuse-reference-figure.png). Native render/extraction logs are alongside them. These are manufacturer research figures, not Ari circuits. See [power component study](../documentation/calculations/POWER_COMPONENT_STUDY.md) for selection limits and arithmetic.

Auxiliary/amplifier sources retained with original hashes and extracted text: [TPS22975](datasheets/tps22975.pdf), SLVSDD0B September2017; [TPS7A20](datasheets/tps7a20.pdf), SBVS338H July2024; [TPS3808](datasheets/tps3808.pdf), SBVS050N August2026; [TXU0104](datasheets/txu0104.pdf), SCES937B February2025. [Retrieval record](../reports/sourcing/auxiliary-power-retrieval.json) includes the unsuccessful Raspberry Pi documentation HTML download; web-reviewed boot settings are not archived-file evidence. The [TAS5805M PBTL reference](../reports/sourcing/tas5805m-pbtl-reference.png) and [electrical table](../reports/sourcing/tas5805m-electrical-table.png) were rendered and visually checked. PDFKit's generic CoreGraphics extraction warning is retained in the logs; originals were not changed. [Domain/support review](../documentation/architecture/AUXILIARY_POWER_AND_AMPLIFIER.md) records the findings and limits.

26November sources: [Bourns SRP1038A](datasheets/bourns-srp1038a.pdf), Rev08/21, primary manufacturer table and rendered curves; [TI TXU0101](datasheets/txu0101.pdf), SCES940A May2024; and [Worldsemi WS2812B-2020-V6](datasheets/ws2812b-2020-v6.pdf). The LED download filename says1.0 but printed revision is **V1.4**; publication date unverified. It is an image-only PDF: PDFKit text contains explicit no-text notices, and pages1–4 were visually checked as recorded in the [selection review](../documentation/architecture/LED_RING_SELECTION.md). Do not infer a revision or pinout from the URL name. [Retrieval records](../reports/sourcing/led-current-variant-retrieval.json) and inventory hashes preserve the actual bytes.

## Stage2 continuation —27November2026

STUSB4500 DS12499Rev8 was retained from the manufacturer's regional host after main-host timeouts. TPS709 SBVS186H/July2021 and MMBT3904LT1/D Rev15/September2026 originals/text are retained; exact URLs/SHA256s are in the source/inventory catalogues. The pinned STUSB4500 NVM example/API files are source-review material only, not integrated, installed, executed or an Ari NVM image; no redistribution license is inferred from public availability. BAT54H v4/October2024 was primary web-reviewed but its local PDF download returned403.

The creator-pasted Seeed reply is preserved under `correspondence/` with source provenance and a hash; it is not an independently accessed email or supplied FPC attachment. Infineon's English controlling IM69D130 Rev1.0/19December2017 and the supplied Chinese version, plus a dated XIAO example HTML snapshot/derived code, are retained. See the [reply review](../documentation/sourcing/SEEED_REPLY_REVIEW_2026-11-27.md) for qualifications. No downloaded firmware binary or physical test is claimed.
