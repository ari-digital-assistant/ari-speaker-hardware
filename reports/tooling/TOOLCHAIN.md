# Environment and KiCad check — 25 November 2026

## Installed environment

- macOS on Apple Silicon (Darwin 27.2.0 reported by `uname`).
- KiCad application `/Applications/KiCad/KiCad.app`, Info.plist **10.0.8**; `/opt/homebrew/bin/kicad-cli` links to its `Contents/MacOS/kicad-cli`.
- CLI `version` returned **10.0.8**. `sch erc`, `sch export pdf`, `pcb drc`, `pcb export step`, Gerber, drill and placement command help returned successfully. See raw `*.log` files and [combined results](toolchain-results.json).
- KiCad GUI was launched through the native app API and visually observed at its project manager window after symbol-library loading, displaying schematic/PCB/library/Gerber/calculator tools. No Ari project was created in it and no global preferences/security settings were changed.
- Git **2.54.0 (Apple Git-157)**; shell default Python **3.13.0**, system `/usr/bin/python3` **3.9.6**; curl **8.7.1**; Swift **6.4.2**. Project scripts use the existing system Python standard library and macOS PDFKit.
- Installed KiCad symbols/footprints/models are under the app's `Contents/SharedSupport`. `pcbnew` was not importable in the tested shell Python; the CLI is the verified automation route. No claim is made that the KiCad Python API/IPC server or a SPICE tool was exercised.
- The first CLI launch took long enough that a separate 15-second probe timed out. The initial process later returned normally; subsequent CLI checks worked. No installation, Gatekeeper change, quarantine removal or dependency addition was used.

## Actual reference-only smoke tests

`scripts/check_toolchain.py` copies the official CM4IO archive extraction to ignored `reports/tooling/work/cm4io/`, supplies version-specific library environment variables to its child process, and writes every command/exit code/stdout/stderr. The upstream archive/extracted files remain unchanged. The inherited reference project rules are preserved, including its configured ignored checks.

| Executed operation | Observed result | Interpretation |
| --- | --- | --- |
| `kicad-cli version --format about` | Exit 0, version 10.0.8 | CLI operational |
| PDF/Gerber/drill/pos/STEP help | Exit 0 | Commands present; Gerber/drill/pos generation itself not exercised |
| Schematic PDF export of official CM4IO | Exit 0; nonempty PDF | Reference export works; first page rendered/visually checked separately |
| ERC JSON, severity all, exit on violations | **Exit 5; 791 findings: 11 errors, 780 warnings** | Checker runs and reports violations; not a clean design and not Ari validation |
| PCB DRC JSON, severity all, exit on violations | **Exit 5; 712 findings: 570 errors, 142 warnings** | Same; inherited rule settings must not be imported as blanket Ari acceptance |
| Board-only STEP export of official CM4IO | Exit 0; nonempty ISO-10303-21 file | Exporter works on reference board; no component models included in this diagnostic export |

Raw reports: [ERC](reference-erc.json), [DRC](reference-drc.json), [reference PDF](reference-cm4io-schematic.pdf), [reference board-only STEP](reference-cm4io-board-only.step). These are **official carrier reference outputs**, not Ari schematic/PCB/manufacturing deliverables.

ERC categories: library symbol mismatch 103; unconnected wire endpoint 232; endpoint off grid 429; library symbol issues 11; footprint links 4; power pin not driven 7; pin not driven 2; pin-to-pin 2; local/global label collision 1. DRC categories: clearance 499; intersecting zones 6; overlapping courtyards 10; footprint type mismatch 5; starved thermal 50; silk-to-edge clearance 16; footprint library mismatch 119; library footprint issue 4; text thickness 3. These results require inspection in any derived design; no genuine violation has been accepted or dismissed here.

Inherited **ignored checks** are exposed in the report JSON. ERC: single_global_label, four_way_junction, simulation_model_issue, footprint_filter. DRC: missing_courtyard, track_not_centered_on_via, tuning_profile_track_geometries, footprint_filters_mismatch, silk_overlap, silk_over_copper, pth_inside_courtyard, npth_inside_courtyard. `--severity-all` includes reported errors/warnings/exclusions but does **not** override rule categories disabled in an inherited project. No agent-added suppression was used; Ari needs its own justified rule configuration. No zero-violation claim is made.

## Warnings and limitations

PDF/ERC logs contain Fontconfig warnings about system font configuration. STEP log warns that legacy zone fill strategy is unsupported and converted on a best-effort basis; it also logs a source-attributes lookup error naming the not-yet-created output file, despite later successful file creation. The original log and output are retained. These are tool/reference compatibility findings to inspect, not proof of acceptable manufactured geometry. No global font configuration or upstream project was edited to hide them.

Only the first reference PDF page receives a visual smoke check; that does not certify readability/correctness of every upstream sheet. The new Ari schematic will require complete PDF review in Stage 2. STEP syntax/file existence does not prove mechanical accuracy. There is no Ari ERC or DRC result because no Ari schematic/board has yet been authorized or created.
