# License, Provenance & Usage Rights

## 1. Asset Identity

- **Project**: Bauhaus Industrial Dual-Arm Balance-Spring Architect Desk Lamp (`gt_architect_desk_lamp.blend`)
- **Authoring Toolchain**: Pure native Blender `4.5.18 LTS` (Python `3.11.15`, Cycles OptiX, zero third-party add-ons)
- **Covered Deliverables**:
  - `gt_architect_desk_lamp.blend` (native editable Blender ground-truth scene)
  - `scripts/build_gt_desk_lamp.py` (clean-room procedural/parametric scene builder)
  - `scripts/verify_gt_desk_lamp.py` (automated read-only verification suite)
  - `render_6views.py` and `scripts/render_finals.py` (audit & showcase render scripts)
  - `previews/six_view_audit.png`, `previews/key_01_hero.png`, `previews/key_02_mechanism.png`, `previews/key_03_optics.png`, `previews/key_04_base_controls.png`, `previews/desk_lamp_1080p.mp4`
  - Documentation (`README.md`, `GT_SPEC_AND_TASKS.md`, `LICENSE_AND_PROVENANCE.md`, `UNIQUENESS_MANIFEST.md`)

---

## 2. Provenance & Clean-Room Origin Declaration

Every component in this repository was **100% independently and originally created from scratch** specifically for this delivery:

| Component | Origin & Method | External Dependencies |
| --- | --- | --- |
| 3D Geometry (212 solid parts, 205 live modifiers) | Generated offline from original parametric Python profiles (`scripts/build_gt_desk_lamp.py`) using native Blender `bpy` meshes, curves, and modifiers | None |
| Materials & Surface Micro-Detail (13 product PBR + studio cyclorama) | 100% procedural Blender shader node networks (`Principled BSDF`, `TexNoise`, `TexWave`, `Bump`, `MapRange`, `ValToRGB`, `ShaderNodeBlackbody`) | None (`0` external images, `0` HDRIs) |
| Mechanical Rig, Constraints & Drivers | 14 native Blender constraints (`LIMIT_ROTATION`, `COPY_ROTATION`, `TRACK_TO`) and 13 safe simple-expression Drivers (`SINGLE_PROP`, `LOC_DIFF`) | None (`0` Python script blocks, `--disable-autoexec` safe) |
| 120-Frame Animation | Native keyframed f-curves across 6 controllers (`1–120`, `24 fps`) | None |
| Verification & Render Scripts | Original Python 3.11 scripts using only Python standard library + Blender bundled `bpy`, `mathutils`, `numpy` | None |
| Previews & 1080p MP4 | Directly rendered from `gt_architect_desk_lamp.blend` via Cycles OptiX and encoded with standard `ffmpeg` (`libx264`) | None |

### Compliance Attestations

1. **Zero Commercial Brand Replicas or Trademarks**: This lamp is an original unbranded Bauhaus-inspired mechanical design. No trademarked brand names, logos, model numbers, or commercial font files are included; the riveted brass specification plate uses purely abstract geometric grooves.
2. **Zero Third-Party or Restricted Assets**: No paid stock meshes, no third-party add-ons, no scraped textures, no commercial HDRIs, and no EULA-restricted / non-commercial libraries (including zero Humanoit / Unreal Engine EULA / SAFE-Hair assets) are used anywhere in the scene or scripts.
3. **Zero Sensitive or Private Data**: Contains zero real production data, zero credentials/API keys/tokens, zero personal identifiable information (PII), and zero hardcoded local workstation paths.

---

## 3. Written License & Authorized Scope

The author grants the commissioning client and authorized downstream recipients a **perpetual, worldwide, non-exclusive, royalty-free, irrevocable license** to use, copy, inspect, analyze, modify, adapt, redistribute internally, and create derivative works from all files in this repository (`.blend` asset, Python scripts, rendered previews, video, and documentation) for:

1. **Internal Evaluation & Quality Auditing** (opening, inspecting, rendering, benchmarking, and automated validation).
2. **Reverse-Engineered Benchmark & Task Creation** (decomposing the scene into executable Blender tasks, unit tests, rubrics, and grading harnesses).
3. **Modification, Adaptation & Derivative Authoring** (editing geometry, modifiers, rigs, drivers, materials, lighting, and scripts).
4. **AI / Machine Learning Model Training, Fine-Tuning & Evaluation** (including dataset ingestion, multimodal/3D/code training, synthetic data pipelines, and automated model evaluation).

### Attribution & Warranty

- Source code and documentation may additionally be treated under permissive MIT-equivalent terms for internal and research workflows with no copyleft or share-alike encumbrance.
- All deliverables are provided "as is", verified against Blender `4.5.18 LTS` clean-startup checks (`--factory-startup --disable-autoexec`).
