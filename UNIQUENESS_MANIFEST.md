# Uniqueness & Zero-Template-Reuse Manifest

## 1. Original Design Signature

- **Asset Title**: *No. 27 Articulated Task Light* — Bauhaus Industrial Dual-Arm Balance-Spring Architect Desk Lamp
- **Primary File**: `gt_architect_desk_lamp.blend` (reproducibly built from `scripts/build_gt_desk_lamp.py`)
- **Design Category**: Hard-complexity industrial product / still-life mechanical GT (`1 BU = 1 m`)

This asset was designed and coded from a blank Blender `4.5.18 LTS` scene with an original industrial proportion system, mechanical linkage architecture, material palette, optical chamber, and automated verification suite. **Zero geometry templates, zero recycled rig hierarchies, zero reused shader libraries, and zero copied verification harnesses** from any other product, architectural, or character GT orders are present.

---

## 2. Distinctive Structural, Material & Kinematic Fingerprint

| Dimension | Exact Specification in This GT |
| --- | --- |
| Overall Footprint & Plinth | `220 mm` diameter stepped sand-cast graphite counterweight plinth (`31.4 mm` rise), `4 mm` carbon-rubber non-slip base pad, `102.6 mm` radius warm-brass perimeter fillet, recessed deep petrol-teal satin enamel top deck |
| Base Instrumentation Cluster | Diamond-knurled warm-brass rotary dimmer dial (`30.7 mm` OD across staggered `96`-segment diamond peaks, `31.6 mm` base skirt) with recessed chapter ring, `31`-tick raised radial dial scale (`Engraved dial scale`, `1.970 mm` underside clearance / `2.090 mm` top face proud of top enamel deck), vermilion indicator needle, nickel (`09  Pivot • nickel`) / vermilion toggle switch, and stepped unbranded riveted brass plate (`3` geometric incisions + `3` index bars) |
| Dual Parallelogram Mechanism | Lower twin parallel arms (`335 mm` center-to-center) + upper twin parallel arms (`305 mm` center-to-center), `36 mm` parallelogram offset, floating elbow and wrist couplers, 3 mirrored deep petrol-teal machined side cheeks (`Base fork`, `Triangular elbow`, `End clevis`), 3 machined nickel (`09  Pivot • nickel`) butterfly wingnuts (`A1`, `B1`, `C1`), 7 multi-piece axle assemblies |
| Variable-Pitch Springs | 3 native `SCREW`-modifier blue-tempered steel springs (`36` / `36` / `39` turns; coil radii `6.3 mm` / `6.3 mm` / `5.7 mm`; wire radii `1.24 mm` / `1.24 mm` / `1.12 mm`, i.e., wire diameters `2.48 mm` / `2.48 mm` / `2.24 mm`), `TRACK_TO` aimed at opposite nickel standoffs with brass shoulders/keepers, `LOC_DIFF`-driven `screw_offset` preserving constant wire cross-section, plus curved native `CURVE` retaining hooks (`foot` & `cap`) |
| Optical Bell & Vent Architecture | `180 mm` max-diameter spun aluminium conical bell (`1.6 mm` live `SOLIDIFY`) with rolled brass lip and shoulder piping, pierced non-destructively by a `24`-slot `ARRAY` + `BOOLEAN` radial crown vent ring cutting cleanly through both outer bell and internal `Parabolic reflector` |
| E27 Socket & Bulb Optics | Ribbed glazed cream porcelain E27 socket, warm brass (`04  Knurled warm brass`) ferrule, 4-turn brass helical contact, borosilicate glass A60 envelope (`SUBSURF` + `SOLIDIFY`, `IOR 1.46`), internal glass stem, lead wires, suspension wires, and `385`-point (`24 × 16 + 1`) coiled tungsten filament (`ShaderNodeBlackbody` `2700 K–5000 K`) |
| Cord & Two-Pin Plug | Un-converted Bezier `CURVE` (`3.45 mm` live bevel radius) with procedural diagonal charcoal-and-ochre two-ply weave (`08  Diagonal two-ply nylon`), stepped 6-rib rubber strain-relief boot, aluminium cable clasp, and moulded two-pin plug seated cleanly on `z = 0.0 mm` |
| Procedural PBR Palette (13) | `01  Graphite • sand cast`, `02  Deep petrol • satin enamel`, `03  Smoked aluminium • linear brush`, `04  Knurled warm brass`, `05  Carbon rubber`, `06  E27 • glazed porcelain`, `07  Borosilicate • IOR 1.46`, `08  Diagonal two-ply nylon`, `09  Pivot • nickel`, `10  Blue tempered spring steel`, `11  Warm ivory • reflector`, `12  Inlaid vermilion`, `13  Drawn tungsten` |
| Quantitative Totals | `248` scene objects, `212` independent solid parts, `205` live modifiers (`7` types), `14` constraints (`5` functional groups), `13` safe simple-expression Drivers, `195,304` evaluated vertices / `186,238` evaluated faces |

---

## 3. Clean-Room Source Integrity (SHA-256)

Every core source file and binary scene below is self-contained, reproducible from scratch with Blender `4.5.18 LTS`, and carries zero external asset links:

| File | SHA-256 |
| --- | --- |
| `gt_architect_desk_lamp.blend` | `CCE84D1199F99BE22EECF1F9DCEAA2F05FBCC9065C6107053D284D935CA4EE4B` |
| `scripts/build_gt_desk_lamp.py` | `653EE0520D61A83CB665B1BA7F1F08C71954D60C665C85D6E205F46849DF7480` |
| `scripts/verify_gt_desk_lamp.py` | `93FB8922D0A7BCDB19FC085392F87F10D7DE7CBB7D9A0B3D773483882B4FE5A5` |
| `render_6views.py` | `6A3D373105ACCE62682EDC81AE8669CEBE9D8BB4EE8E70DAC6DFE65EE5CFBEAE` |
| `scripts/render_finals.py` | `C566877DE8B53B682FA170BC5007F6B68CB8591D8EEF14FE92799F8360542155` |

---

## 4. Non-Duplication Attestation

- Built exclusively for this desk-lamp order; not cloned from, templated off, or shared with any other product, appliance, furniture, architecture, or character GT asset.
- Full parametric construction history is transparently preserved in `scripts/build_gt_desk_lamp.py` so every dimension, bevel width, spring count, vent angle, shader parameter, constraint limit, and animation keyframe is auditable in plain text.
