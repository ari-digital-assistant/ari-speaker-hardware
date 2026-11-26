# CM5 carrier, power and control update

25 November 2026. Stage 1 working proposal; no Ari schematic/layout or electrical validation.

## Reference now obtained

The official [CM5IO revision 2 design archive](https://pip-assets.raspberrypi.com/categories/1098-design-files/documents/RP-008099-DD-1-CM5%20IO%20Board%2C%20revision%202%2C%20KiCAD%20files..zip?disposition=attachment) is retained as `references/reference-designs/cm5io-downloaded.zip`, SHA-256 `48b14a6757b0edc0ac110331445f35a4212b5ce432bdcec6605c99431b59496b`. Original extraction is `cm5io-upstream/`; manufacturer notices/README are retained. README specifies KiCad 9. This is reference CAD, not Ari design.

Installed KiCad 10.0.8 exported the upstream schematic PDF successfully: [command record](../../reports/tooling/cm5-reference/commands.json), [raw log](../../reports/tooling/cm5-reference/schematic-pdf.log), [reference PDF](../../reports/tooling/cm5-reference/upstream-cm5io-reference.pdf). Fontconfig warnings are retained. No new ERC/DRC run or visual/pin validation is claimed. Export changed only upstream `CM5IO.kicad_prl`; it was restored byte-for-byte from the archive, with [repair record](../../reports/tooling/cm5-reference/upstream-preservation-repair.json). Future tool exports must run on an isolated copy. The reference-integrity script now checks both CM4IO and CM5IO against their archives.

## Working component/control choices

- Use official CM5IO candidate receptacle **Amphenol 10164227-1001A1RLF**, two per module; exact part occurs in upstream `CM5_GPIO.kicad_sch` Field5/Field6. Do not carry the earlier Hirose choice across by assumption. [Amphenol catalogue](https://www.amphenol-cs.com/product/101642271001a1rlf.html) gives 100 contacts, 0.4mm pitch, 1.5mm mating height and **0.3A/contact**. CM5 datasheet Appendix B.1.2 separately states the new-brand connectors were tested to higher currents. Those facts do not establish an arbitrary uprated connector limit: qualify the actual mated pair, load sharing, temperatures and process before fabrication. Manufacturer drawing web view indicates 260°C peak/10s; local download returned HTTP403, so no local drawing/hash or completed reflow qualification is claimed.
- Use **CM5 native PWR_BUT** as the working rear-button approach, avoiding a separate LTC2954 unless validation identifies a missing behavior. [CM5 datasheet](../../references/datasheets/cm5.pdf), Release 4/build 19 November 2026, §2.12.2 documents a brief low action and holding low >5 seconds for forced shutdown. §3.2 requires OS shutdown before removing supply. This fits the approved user-visible direction, subject to the actual OS/kernel and button tests.
- PMIC_EN can place CM5 into its lowest power-down state after OS shutdown. Design auxiliary-rail/amp enable gating so microphone/LED/amp branches do not remain inadvertently active or backfeed the module when it is off. No direct 19V-to-CM5 pin connection; no assumed 19V-tolerant control input. The rear button is not an inline 19V switch. Exact gating/supervision parts remain to select from actual current/sequence constraints.
- Automatic startup on power restoration remains an approved behavior to test, including brownout loops and distinction from a normal deliberate button shutdown. Native button support does not by itself prove that complete behavior.
- Retain **TPS56838RPAR** 8A-class buck as the working 5V converter candidate; current/thermal/layout and support passives remain to design. The 8A device rating is not permission to draw 8A through the module contacts.
- Retain **TPS26631PWPR** protected input/eFuse candidate and external reverse FET concept; no reverse FET, TVS, threshold or fault SOA is approved by this selection. Live LCSC stock is only one part; a usable assembly-batch source remains unresolved.

The subsequent [power-component study](../calculations/POWER_COMPONENT_STUDY.md) adds working **XAL7070-472MEC**, **2× GRM32ER71E226KE15L**, **CSD19537Q3** and **BSS138LT1G** candidates. It calculates feedback/current/threshold corners and distinguishes DC cutoff from unresolved fast-transient protection. The [support candidate list](POWER_COMPONENT_CANDIDATES.csv) expands the architectural bundles without counting them twice. Exact input protection, auxiliary-rail gating and remaining support parts are still open; no detailed circuit is approved.

The [auxiliary and amplifier continuation](AUXILIARY_POWER_AND_AMPLIFIER.md) proposes TPS22975DSGR peripheral switching, TPS3808G33DBVR rail supervision, a separate TPS7A2033PDBVR amplifier DVDD supply and TXU0104PWR signal-domain buffering. These advance component selection; they do not close the sequencing, backfeed, transient, connector, thermal or sourcing gates. The external auxiliary rail is never tied to CM5_3.3V/GPIO_VREF. Normal shutdown and automatic outage restart still need the exact CM5 EEPROM/OS tests.

26November working-part update: Bourns SRP1038A-4R7M replaces the buck inductor and SRP1038A-100M replaces the source-blocked amplifier inductors, with new footprints and revised loss screens. The [LED ring selection](LED_RING_SELECTION.md) chooses WS2812B-2020-V6 and TXU0101DCKR instead of the older LED/buffer comparison. Its existing60mA-per-LED power allocation remains until measurement; no adapter downsizing is inferred. All choices remain proposals withinStage1.

## Updated allocation calculation

[Reproducible result](../../reports/calculations/cm5-power-budget.json): run `scripts/cm5_power_budget.py`. CM5 Appendix B.3 calls for a design accommodating 5V at up to 2.5A. Allocate 12.5W to the module, 3W to Flex, 7.2W to the comparison 24-LED ring and 2W to carrier/3V3/controls. The latter three remain unmeasured allocations; exact ring choice is not frozen. Removed external USB host allocation is zero. No independent Ethernet power saving is invented.

Total allocated 5V load: **24.7W / 4.94A**; with chosen 20% current margin, 5.928A. At assumed 90% buck and 88% amplifier efficiencies plus 0.5W input overhead:

| Audio electrical output scenario | Calculated adapter load | With chosen 20% margin |
| ---: | ---: | ---: |
| 15W | 44.99W | 53.99W |
| 20W | 50.67W | 60.81W |
| 25W | 56.35W | 67.62W |
| 30W | 62.04W | 74.44W |

**26November update: the90W desktop-brick default is withdrawn after creator objection; review a compact USB-C wall supply instead.** The table above preserves the original allocation, not a measured minimum requirement. See [revised power options](COMPACT_USB_C_POWER.md). A 65W adapter is not automatically disqualified for all configurations: the 20W scenario fits the chosen arithmetic margin, while 25/30W do not. Final selection requires real support-component losses, input tolerance/cable drop, inrush, safe driver protection, connector limits and thermal derating. No total-system worst-case measurement or fanless validation exists.
