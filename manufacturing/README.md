# Manufacturing release — not yet created

Stage 1 contains no Ari Gerbers, drills, assembly BOM/CPL or released STEP files. Files under `references/` and `reports/tooling/` belong to the official CM4IO reference/tool smoke checks and **must not be submitted as Ari manufacturing data**.

Current JLCPCB documentation was inspected on 25 November 2026:

- [BOM requirements](https://jlcpcb.com/help/article/bill-of-materials-for-pcb-assembly): CSV/XLS/XLSX route, part description/comment, designator, footprint and supplier part number as applicable.
- [CPL requirements](https://jlcpcb.com/help/article/pick-place-file-for-pcb-assembly): reference designator, X/Y centres, rotation and top/bottom side; reconcile exact field names/units against current uploader at export time.
- [Assembly capabilities](https://jlcpcb.com/capabilities/pcb-assembly-capabilities) and [controlled impedance](https://jlcpcb.com/impedance): service type, layer/finish/thickness, pitch, panel/fiducial/rail, sourcing and stack-up constraints vary. Do not assume an LCSC catalogue part is currently eligible/in stock for the chosen JLC service.

After reviewed design, export fabrication layers/outline/mask/silk/paste and separated plated/non-plated drill data as supported; include stack-up/fabrication notes, BOM/CPL with actual population variants, assembly drawings, schematic PDF, CAD/STEP and review renders. Verify package polarity, origin, bottom-side interpretation and rotations visually in the manufacturer's preview. Retain hashes and ERC/DRC reports for the exact release commit. Recheck format requirements at Stage 4; these research snapshots may change.

No order, upload or payment has occurred. Purchases/manufacturing submission require explicit creator authorization after independent professional review.
