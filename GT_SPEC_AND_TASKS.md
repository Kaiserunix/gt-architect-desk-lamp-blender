# GT Specification & Reverse-Engineered Blender Benchmark Tasks

> **Asset**: Bauhaus Industrial Dual-Arm Balance-Spring Architect Desk Lamp (`gt_architect_desk_lamp.blend`)  
> **Target Tooling**: Native Blender `4.5.18 LTS` (Python `3.11.15`, Cycles OptiX / CPU, zero third-party add-ons)  
> **Unit System**: Real Metric (`1 BU = 1 m`, display length `MILLIMETERS`)  
> **Animation / Rig / Drivers**: 120 frames @ `24 fps` (`5.0 s`), 5 functional mechanical constraint groups (`14` active constraints), `13` safe simple-expression Drivers (`--disable-autoexec` compliant), zero Geometry Nodes, zero Physics/Simulation bakes required.

---

## 1. Ground-Truth Engineering Overview

`gt_architect_desk_lamp.blend` delivers a single complete, non-destructive industrial product asset constructed purely from native Blender primitives, modifiers, curves, constraints, Drivers, and procedural PBR shader networks. All studio lighting, seamless cyclorama sweep, and camera objects are placed strictly at Scene Root outside the five product collections so product-only metrics remain exact.

### 1.1 Collection Hierarchy & Verified Inventory

| Collection | Solid Parts | Core Sub-Assemblies |
| --- | ---: | --- |
| `01_Weighted_Base_Switch` | 35 | Stepped sand-cast iron counterweight plinth, non-slip rubber foot, brass perimeter fillet, petrol enamel top deck, bearing housing + flange screws, diamond-knurled warm-brass dimmer dial (`CTRL • Dimmer`, `30.7 mm` knurled OD / `31.6 mm` base skirt) + recessed chapter ring + raised radial tick scale (`Engraved dial scale`, `1.970 mm` underside clearance / `2.090 mm` top face proud of top enamel) + vermilion needle, red-tipped nickel toggle lever (`Power lever`), unbranded riveted brass specification plate |
| `02_Parallel_Arms_Springs` | 62 | 360° rotating azimuth sleeve, fork bridge, twin parallel lower arms (`335 mm` span) & upper arms (`305 mm` span) with recessed webs and machined bearing eyes, 3 live `SCREW`-modifier tension springs (`Spring 1`–`3`) with nickel (`09  Pivot • nickel`) standoffs, warm brass (`04  Knurled warm brass`) shoulders/keepers, and curved end hooks (`foot`/`cap`) |
| `03_Joints_Fasteners` | 74 | Mirrored petrol-enamel side cheeks (`Base fork`, `Triangular elbow`, `End clevis`), nickel cross pins, fibre seals, brass thrust washers, nickel hex nuts with proud hex keyway bosses (`~0.095 mm`), 3 machined nickel butterfly wingnuts (`A1`, `B1`, `C1`), elbow damping drum, upper cross spacer |
| `04_LampHead_Bulb_Optics` | 20 | Head trunnion, ribbed socket cap, spun aluminium bell (`Spun aluminium bell`) pierced with 24 radial crown vents, rolled brass lip, shoulder piping, perforated parabolic reflector (`Parabolic reflector`), warm ivory liner, ribbed glazed porcelain E27 socket, ferrule + helical contact, borosilicate glass A60 envelope (`SUBSURF` + `SOLIDIFY`), glass stem, leads, suspension wires, coiled tungsten filament (`Coiled tungsten`), plus Driver-linked `Lamp • spot` and `Lamp • filament_glow` lights |
| `05_Braided_Cord_Plug` | 21 | Native live-bevel `CURVE` braided power lead (`Braided power lead`), cable gland, brass ferrule, 6-segment stepped rubber strain-relief boot, aluminium cable clasp, moulded two-pin plug with grips, insulating face, and brass electrodes |
| **Product Total** | **212** | **248 total scene objects** (including control empties, lamp lights, hidden boolean cutter, and scene-root studio objects) |

### 1.2 Verified Native Non-Destructive Metrics

All values below are verified under `blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python scripts/verify_gt_desk_lamp.py`:

- **Live Un-Applied Modifiers**: `205` active modifiers spanning all 7 native types:
  - `BEVEL`: `190` | `SOLIDIFY`: `5` | `SCREW`: `3` | `MIRROR`: `3` | `BOOLEAN`: `2` | `SUBSURF`: `1` | `ARRAY`: `1`
- **Evaluated Product Topology** (excluding scene-root studio geometry):
  - Base meshes: `29,624` vertices / `22,359` faces
  - Evaluated (including modifiers & native curves): `195,304` vertices / `186,238` faces
- **Procedural PBR Materials**: `13` distinct product shader networks (`01  Graphite • sand cast` through `13  Drawn tungsten`), zero external texture dependencies, `missing_files == []`, `external_libraries == []`, `D.texts == []`.
- **Kinematic Precision across 120 Frames**:
  - Parallelogram parallelism max error: verifier reports `0.000000°` (float64 vector cross-check `~0.0000085°`; threshold `<= 0.5°`)
  - Four-bar joint closure max error: `0.000127 mm` (threshold `<= 0.5 mm`)
  - Variable-pitch spring length max error: `0.000042 mm` (threshold `<= 0.5 mm`)
  - Spring helix-to-hook continuity max error: `0.000076 mm`
  - Spring 3 minimum separating gap across 120 frames: `~6.350 mm` (`6.349993 mm` to `Upper B web • near`), `~6.680 mm` (`6.679994 mm` to `Upper B • near`), `~13.680 mm` (`13.679994 mm` to `Upper spring lug`)
  - Floor contact (`z = 0`): `Non-slip foot` `0.0 mm`, `Moulded plug` `0.0 mm`, `Plug grip 0–3` `0.0 mm`, `Braided power lead` `-0.0000007 mm`.

### 1.3 Animation Timeline (`1–120`, `24 fps`)

| Frame Range | Marker | Action |
| --- | --- | --- |
| `1–7` | `Standby` | Lamp OFF (`CTRL • Dimmer = -135°`, `0 W`, `2700 K`), toggle lever held in OFF position (`-21°`) |
| `8–24` | `Warm` | Toggle switches ON (`-10.11°` at frame 8, reaching `+21°` at frame 10); dimmer rotates toward warm amber (`3200 K` at frame 18, `3722 K` at frame 24) |
| `25–48` | `Lift` | Turntable yaws, lower parallelogram arm lifts (`-31° → -18°`), springs 1–3 dynamically adjust pitch |
| `49–72` | `Reach` | Elbow folds (`87° → 96°`) and shade tilts (`-91° → -107°`) while four-bar plates remain vertical |
| `73–96` | `Daylight` | Dimmer sweeps to maximum (`+135°`), ramping optics to `5000 K` daylight (`36.0 W` spot, `6.5 W` bulb glow, `140.0` filament emission) |
| `97–120` | `Hold` | Smooth return to final hero display pose (`yaw = 0°`, full daylight illumination) |

---

## 2. Reverse-Engineered Executable Benchmark Tasks (`T01`–`T04`)

Each task below is designed to be extracted independently from `gt_architect_desk_lamp.blend` for automated Blender modeling/rigging/shading evaluation.

### Task `T01` · Twin-Bar Parallelogram Linkage & Variable-Pitch Tension Springs

- **Goal**: Construct an articulated dual-stage parallelogram arm assembly with 360° azimuth rotation, clamped local travel limits on all four joints, floating couplers, and three live `SCREW`-modifier tension springs whose pitch adapts dynamically to anchor distance without distorting wire cross-section gauge.
- **Required Native Structures**:
  - Four joint controllers with local `LIMIT_ROTATION` (`use_transform_limit=True`):
    - `CTRL • Turntable`: Z `[-180°, +180°]`
    - `CTRL • Lower`: Y `[-44°, -12°]`
    - `CTRL • Elbow`: Y `[+72°, +111°]`
    - `CTRL • Shade`: Y `[-110°, -64°]`
  - Four world-space `COPY_ROTATION` links maintaining parallelogram closure (`Lower return`, `Upper return`, `Elbow floating plate`, `Wrist floating plate`).
  - Three tension springs (`Spring 1`, `Spring 2`, `Spring 3`), each using a live `SCREW` modifier (`iterations` fixed, `screw_offset` driven by a `LOC_DIFF` simple expression between `S{i} start` and `S{i} end`), a `TRACK_TO` constraint (`TRACK_Z`, `UP_Y`) aiming at `S{i} end`, and native `CURVE` curved end hooks (`Spring {i} foot` / `Spring {i} cap`).
- **Quantitative Pass Criteria**:
  1. All 4 joint limits clamp out-of-range inputs (`lo - 3°`, `hi + 3°`) within `0.001°` (turntable wraps cleanly across `±180°`).
  2. Evaluated across frames `1–120`: parallelogram direction error `<= 0.5°`, joint closure error `<= 0.5 mm`, spring endpoint tracking error `<= 0.5 mm`, and wire gauge stays invariant.
  3. Non-trivial motion spans across the timeline (`min(spans) > 0.1`) with zero clipping between `Spring 3` and the upper arm assembly.
- **Verification Command**:
  ```bash
  blender --background --factory-startup --disable-autoexec gt_architect_desk_lamp.blend \
    --python-exit-code 1 --python scripts/verify_gt_desk_lamp.py -- --check-editability --check-kinematics --check-animation
  ```

---

### Task `T02` · Spun Conical Bell Shade, 24-Slot Radial Vent Array & Perforated Reflector

- **Goal**: Model a non-destructive spun aluminium conical bell lampshade with rolled brass lip, shoulder piping, warm ivory inner liner, and an editable 24-slot radial crown ventilation array that cleanly pierces both the outer bell and the internal parabolic reflector so heat and warm bulb light pass through unobstructed.
- **Required Native Structures**:
  - `Spun aluminium bell` with live `SOLIDIFY` (`1.6 mm` wall thickness), live `BOOLEAN` (`DIFFERENCE`, `EXACT` solver targeting hidden cutter `Vent array tool`), and live `BEVEL`.
  - `Vent array tool` driven by a live `ARRAY` modifier (`count = 24`, `use_object_offset = True`, referencing `Vent index • 15 deg` rotated by `15°` around Z).
  - Separate `Parabolic reflector` (also pierced non-destructively by `Vent array tool`) and `Ivory liner` with live `SOLIDIFY` modifiers, plus independent `Rolled brass lip` and `Shoulder piping`.
- **Quantitative Pass Criteria**:
  1. `Vent array tool` retains its un-applied `ARRAY` modifier (`count == 24`, evaluated vertex count equals `24 × base vertices`).
  2. 48-ray vertical BVH probe around the vent ring (`0°` to `352.5°` every `7.5°`) on the combined evaluated bell + reflector returns exact alternating hits `[False, True] * 24` (24 clear slots, 24 solid lands).
  3. 24 oblique ray casts from the internal bulb filament center through every vent slot clear both reflector and bell without occlusion (`clear_rays == 24`).
- **Verification Command**:
  ```bash
  blender --background --factory-startup --disable-autoexec gt_architect_desk_lamp.blend \
    --python-exit-code 1 --python scripts/verify_gt_desk_lamp.py -- --check-editability
  ```

---

### Task `T03` · Safe-Mode Rotary Dimmer Driver (Dual Light Output + 2700 K–5000 K Blackbody)

- **Goal**: Link the physical rotary dimmer knob (`CTRL • Dimmer`, local Z-rotation `[-135°, +135°]`) via Blender Drivers to simultaneously regulate: (a) main directional task light power (`Lamp • spot`, `0 → 36.0 W`), (b) internal bulb point light power (`Lamp • filament_glow`, `0 → 6.5 W`), (c) RGB light chromaticity on both lights, (d) Blackbody color temperature (`2700 K → 5000 K`) on the tungsten shader node, and (e) tungsten filament `Emission Strength` (`0 → 140.0`).
- **Required Native Constraints**:
  - Normalized control input: $u = \mathrm{clamp}((\theta + 135^\circ) / 270^\circ, 0, 1)$, quadratic power curve ($P \propto u^2$), linear Kelvin ramp ($T = 2700 + 2300 u$).
  - Every Driver must satisfy `d.is_valid`, `d.driver.is_valid`, and `d.driver.is_simple_expression == True` so it evaluates cleanly under `--disable-autoexec` without any Python script data-blocks.
- **Quantitative Pass Criteria**:
  - At `-135°`: `Lamp • spot == 0.0 W`, `Lamp • filament_glow == 0.0 W`, `T == 2700.0 K`, `Emission == 0.0`.
  - At `0°`: `Lamp • spot == 9.0 W`, `Lamp • filament_glow == 1.625 W`, `T == 3850.0 K`, `Emission == 35.0`.
  - At `+135°`: `Lamp • spot == 36.0 W`, `Lamp • filament_glow == 6.5 W`, `T == 5000.0 K`, `Emission == 140.0`.
  - All power, Kelvin (`error < 1 K`), emission, and green/blue color channels increase strictly monotonically from `-135° → 0° → +135°`.
- **Verification Command**:
  ```bash
  blender --background --factory-startup --disable-autoexec gt_architect_desk_lamp.blend \
    --python-exit-code 1 --python scripts/verify_gt_desk_lamp.py -- --check-integrity --check-kinematics
  ```

---

### Task `T04` · Internal E27 Optical Stack, Procedural PBR Suite & Live-Curve Braided Power Lead

- **Goal**: Build a complete internal E27 porcelain-and-tungsten bulb assembly inside a transmissive borosilicate A60 glass envelope, pair it with at least 8 differentiated procedural PBR materials (GT delivers 13), and route a native editable `CURVE` diagonal braided power cord with strain-relief boot and moulded two-pin plug seated cleanly on `z = 0`.
- **Required Native Structures**:
  - `E27 porcelain`, `E27 ferrule`, `E27 helical contact`, `A60 clear envelope` (live `SUBSURF` + `SOLIDIFY`, `Transmission Weight > 0.95`, `IOR = 1.46`), `Glass stem`, `Lead -1/1`, `Suspension -1/1`, and `Coiled tungsten` (linked `ShaderNodeBlackbody → Principled BSDF Emission Color`).
  - `Braided power lead` retained as an un-converted `CURVE` (`bevel_depth > 0`, `> 6` Bezier control points) shaded with procedural cross-diagonal weave (`08  Diagonal two-ply nylon`), exiting a stepped strain-relief boot (`Cable gland`, `Gland ferrule`, `Flex boot 0–5`, `Cable clasp`) into `Moulded plug` with brass electrodes.
- **Quantitative Pass Criteria**:
  1. `missing_files == []`, `external_libraries == []`, zero undefined shader nodes, `>= 8` distinct procedural PBR materials (`13` delivered).
  2. `Braided power lead` remains a native `CURVE` with live bevel; floor contact for `Non-slip foot`, `Moulded plug`, `Plug grip 0–3`, and `Braided power lead` lies within `[-0.5 mm, +0.5 mm]` of `z = 0`.
  3. All 5 required collections contain their specified structural components (`>= 40` solid parts; `212` delivered).
- **Verification Command**:
  ```bash
  blender --background --factory-startup --disable-autoexec gt_architect_desk_lamp.blend \
    --python-exit-code 1 --python scripts/verify_gt_desk_lamp.py -- --check-integrity --check-editability --check-complexity
  ```

---

## 3. Full Reproducibility Commands

All verification and rendering commands run cleanly from the repository root with zero external plugins:

```bash
# 1. Clean open check
blender --background --factory-startup --disable-autoexec gt_architect_desk_lamp.blend \
  --python-exit-code 1 \
  --python-expr "import bpy; print(bpy.app.version_string, len(bpy.data.objects)); assert bpy.app.version==(4,5,18); assert len(bpy.data.objects)>=40"

# 2. Full automated GT verification suite (all 5 checks)
blender --background --factory-startup --disable-autoexec \
  --python-exit-code 1 --python scripts/verify_gt_desk_lamp.py

# 3. Rebuild the .blend deterministically from source script
blender --background --factory-startup --disable-autoexec \
  --python-exit-code 1 --python scripts/build_gt_desk_lamp.py -- --overwrite

# 4. Re-render 6-view orthographic audit sheet (draft or final 1024px)
blender --background --factory-startup --disable-autoexec gt_architect_desk_lamp.blend \
  --python-exit-code 1 --python render_6views.py -- --size 1024 --samples 64 --overwrite

# 5. Dry-run final perspective stills & 120-frame video camera validation
blender --background --factory-startup --disable-autoexec gt_architect_desk_lamp.blend \
  --python-exit-code 1 --python scripts/render_finals.py -- --dry-run
```
