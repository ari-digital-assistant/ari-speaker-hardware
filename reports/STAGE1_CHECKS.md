# Stage 1 research-package checks

Date: 26 November 2026.

**These checks assess files, arithmetic and recorded tool behavior. They are not electrical, privacy, acoustic, safety or manufacturing validation.**

| Check | Result | Evidence / limit |
| --- | --- | --- |
| Required research documents | PASS | 17 required files |
| Local document links | PASS | 242 local links checked;  |
| Architectural BOM fields | PASS | 42 rows; TBD is explicit and not a verified part |
| BOM item IDs unique | PASS | No duplicate item IDs |
| Expanded candidate BOM integrity | PASS | Parent bundles exist, candidate fields filled, child IDs unique; not an assembly BOM |
| Cost status disclosed | PASS | Current totals are TBD; unverified allowance model withdrawn |
| Power budget internally consistent | PASS | Allocated 5V loads agree with current; not a measured worst-case limit |
| Recorded KiCad execution | PASS | Reference PDF/STEP exports exit 0; warnings retained |
| Reference violations retained | PASS | Nonzero ERC/DRC is disclosed, not changed to a pass |
| PDF/STEP file signatures | PASS | Basic file identity only; no claim of geometric/electrical correctness |
| Stage 1 scope retained | PASS | No unapproved Ari schematic/PCB created |
| Reference integrity | PASS | PASS: 175 reference artifacts verified; extracted CM4IO and CM5IO are byte-identical to their archives. |

Physical tests: **not performed**. ReSpeaker Flex component choice: **creator-approved 25 November 2026**, subject to interface/privacy checks. Rear power-button behavior: **creator-approved 25 November 2026**; exact circuit/timing and other architectural choices pending. Mono output: **creator-approved 25 November 2026**; amplifier/driver/interface choices remain proposed. CM5 wireless / 4GB / 32GB component direction: **creator-approved 25 November 2026**; CM4-based reference circuits and power allocations require CM5 review. Ari ERC/DRC: **not applicable yet; no Ari design exists**. Reference ERC/DRC contain violations and inherited ignored categories as documented in `tooling/TOOLCHAIN.md`.

Reproduce: `/usr/bin/python3 scripts/check_stage1.py`.

Creator status update26November2026: **Stage1 requirements/research complete and accepted with primary/fallback alternatives**. Stage2 is next, not started. Exact circuit/performance/privacy checks and complete cost remain open; acceptance is not a hardware test result. See `../documentation/review/STAGE2_HANDOFF.md`.
