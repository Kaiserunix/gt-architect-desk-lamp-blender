# Bauhaus Industrial Dual-Arm Balance-Spring Architect Desk Lamp (Blender GT)

Native, non-destructive **Blender 4.5.18 LTS** industrial product Ground Truth (`gt_architect_desk_lamp.blend`) designed for reverse-engineered 3D modeling, rigging, shading, and automated verification benchmarks.

![Hero Render](previews/key_01_hero.png)

## Quick Summary

| Property | Verified Value |
| --- | --- |
| Primary Scene | `gt_architect_desk_lamp.blend` (clean open under `--factory-startup --disable-autoexec`) |
| Authoring Version | Blender `4.5.18 LTS` (Python `3.11.15`, Cycles OptiX / CPU, zero third-party add-ons) |
| Units | Real Metric (`1 BU = 1 m`, display in `MILLIMETERS`) |
| Collections & Solid Parts | `5` named collections, `212` independent solid parts (`248` total scene objects) |
| Live Non-Destructive Modifiers | `205` active un-applied modifiers (`BEVEL` 190, `SOLIDIFY` 5, `SCREW` 3, `MIRROR` 3, `BOOLEAN` 2, `SUBSURF` 1, `ARRAY` 1) |
| Evaluated Product Topology | Base mesh `29,624 V / 22,359 F` → Evaluated `195,304 V / 186,238 F` (excluding studio cyclorama) |
| Procedural PBR Materials | `13` distinct product procedural shader networks (`0` external images, `0` external libraries) |
| Rig / Constraints / Drivers | `14` active constraints across `5` functional groups; `13` safe simple-expression Drivers (`--disable-autoexec` compliant) |
| Animation & Simulation | `120` frames @ `24 fps` (`5.0 s`), OFF → warm amber (`3200–3722 K`) → arm lift & reach → daylight (`5000 K`); no Geometry Nodes, no baked Physics required |
| Provenance & License | 100% independent original creation; written license covers internal evaluation, analysis, derivative benchmark task authoring, and AI model training/evaluation (see [LICENSE_AND_PROVENANCE.md](LICENSE_AND_PROVENANCE.md)) |

---

## Visual Previews

### Six-View Calibrated Orthographic Audit (`3072 × 2048`)
![Six-View Audit Sheet](previews/six_view_audit.png)

### Key 1080p Showcase Stills & 120-Frame Video
| Preview | Description |
| --- | --- |
| [previews/key_01_hero.png](previews/key_01_hero.png) | `1920 × 1080` hero 3/4 view (full daylight `5000 K` pool, glowing 24-slot crown vents, braided cord & plug) |
| [previews/key_02_mechanism.png](previews/key_02_mechanism.png) | `1920 × 1080` macro of triangular petrol-enamel elbow cheek, nickel (`09  Pivot • nickel`) butterfly wingnut, warm brass washers, twin brushed aluminium arms, and coiled steel springs with curved hooks |
| [previews/key_03_optics.png](previews/key_03_optics.png) | `1920 × 1080` optical macro showing rolled brass rim, ivory liner, 24-slot perforated parabolic reflector, glazed E27 porcelain socket, borosilicate glass A60 bulb, and glowing coiled tungsten filament |
| [previews/key_04_base_controls.png](previews/key_04_base_controls.png) | `1920 × 1080` macro of sand-cast graphite counterweight plinth, diamond-knurled warm-brass dimmer dial (`30.7 mm` OD), raised radial tick scale (`Engraved dial scale`), red-tipped nickel toggle switch, riveted brass plate, and diagonal braided textile cord |
| [previews/desk_lamp_1080p.mp4](previews/desk_lamp_1080p.mp4) | `1920 × 1080`, `24 fps`, `120` decoded frames (`5.00 s`), `H.264 High / yuv420p` (`~4.17 Mbps`, `2.61 MB`, `+faststart`) |

---

## Repository Contents

```text
.
├── gt_architect_desk_lamp.blend      # Native editable Blender 4.5.18 LTS ground-truth scene
├── README.md                         # Overview, verified metrics, and reproduction commands
├── GT_SPEC_AND_TASKS.md              # Engineering specification + 4 verifiable benchmark tasks (T01–T04)
├── LICENSE_AND_PROVENANCE.md         # Clean-room origin declaration & AI training/evaluation license
├── UNIQUENESS_MANIFEST.md            # Dimensional fingerprint, SHA-256 checksums, zero-reuse attestation
├── render_6views.py                  # Calibrated 6-view orthographic audit script (memory-only, no .blend write)
├── scripts/
│   ├── build_gt_desk_lamp.py         # Deterministic clean-room parametric scene builder
│   ├── verify_gt_desk_lamp.py        # Read-only 5-suite automated acceptance verifier
│   └── render_finals.py              # Perspective stills & resumable 120-frame sequence renderer
└── previews/
    ├── six_view_audit.png            # 3072×2048 6-view orthographic audit sheet
    ├── key_01_hero.png               # 1920×1080 hero shot
    ├── key_02_mechanism.png          # 1920×1080 mechanical joint & springs macro
    ├── key_03_optics.png             # 1920×1080 shade vents, E27 & filament macro
    ├── key_04_base_controls.png      # 1920×1080 base dial, switch & braided cord macro
    └── desk_lamp_1080p.mp4           # 120-frame 1080p 24fps H.264 showcase animation
```

---

## Reproducible Verification Commands

All commands run from the repository root with Blender `4.5.18 LTS` in clean safe mode (`--factory-startup --disable-autoexec`):

```bash
# 1. Verify clean open & object count
blender --background --factory-startup --disable-autoexec gt_architect_desk_lamp.blend \
  --python-exit-code 1 \
  --python-expr "import bpy; print(bpy.app.version_string, len(bpy.data.objects)); assert bpy.app.version==(4,5,18); assert len(bpy.data.objects)>=40"

# 2. Run all 5 automated GT acceptance checks (integrity, editability, complexity, kinematics, animation)
blender --background --factory-startup --disable-autoexec \
  --python-exit-code 1 --python scripts/verify_gt_desk_lamp.py

# 3. Verify MP4 stream metadata with ffprobe
ffprobe -v error -count_frames -select_streams v:0 \
  -show_entries stream=codec_name,profile,pix_fmt,width,height,avg_frame_rate,nb_read_frames \
  -show_entries format=duration,size -of json previews/desk_lamp_1080p.mp4

# 4. (Optional) Deterministically rebuild .blend from source script
blender --background --factory-startup --disable-autoexec \
  --python-exit-code 1 --python scripts/build_gt_desk_lamp.py -- --overwrite
```

---

## Verified Acceptance Summary

- **Integrity**: `missing_files == []`, `external_libraries == []`, `unpacked == []`, `13` procedural material networks, `13` valid simple-expression Drivers.
- **Editability**: `212` independent solid parts, `205` active modifiers across 7 native types, `24` verified through-cut radial crown & reflector vents (`[False, True] * 24` vertical BVH + `24/24` oblique filament rays), live `CURVE` braided power lead, floor contact `<= 0.001 mm`.
- **Kinematics & Dimmer**: Local joint travel clamping verified within `0.001°`; rotary dimmer `-135° / 0° / +135°` drives `Lamp • spot` (`0 / 9 / 36 W`), `Lamp • filament_glow` (`0 / 1.625 / 6.5 W`), Blackbody temperature (`2700 / 3850 / 5000 K`), and filament emission (`0 / 35 / 140`).
- **120-Frame Animation & Clearance**: verifier reports `0.000000°` max parallelogram angle error (float64 cross-check `~0.0000085°`), `0.000127 mm` max linkage closure error, `0.000042 mm` max spring length error, `0.000076 mm` max spring hook error, and minimum Spring 3 separating gaps of `~6.350 mm` (`6.349993 mm` web) / `~6.680 mm` (`6.679994 mm` arm) / `~13.680 mm` (`13.679994 mm` lug) across all 120 frames.
- **Documentation & Benchmark Tasks**: Full specification and 4 executable reverse-engineered tasks (`T01`–`T04`) in [GT_SPEC_AND_TASKS.md](GT_SPEC_AND_TASKS.md); provenance & rights in [LICENSE_AND_PROVENANCE.md](LICENSE_AND_PROVENANCE.md); uniqueness & checksums in [UNIQUENESS_MANIFEST.md](UNIQUENESS_MANIFEST.md).
