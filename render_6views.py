"""Six calibrated orthographic views. All camera changes are in memory only."""
import argparse
from pathlib import Path
import sys

import bpy
from mathutils import Vector
import numpy as np

ROOT = Path(__file__).resolve().parent
GT = ROOT / 'gt_architect_desk_lamp.blend'
VIEWS = [
    ('01_front_off', 1, (0, -1, .22)),
    ('02_three_quarter_on', 96, (-.49, -1, .65)),
    ('03_side_linkage', 48, (-.66, -1, .10)),
    ('04_rear_cord', 120, (-.21, 1, 1.12)),
    ('05_spring_joint', 72, (.27, -1, .26)),
    ('06_shade_optics', 36, (.155, -.69, -1)),
]


def load_project():
    assert bpy.app.background and bpy.app.version == (4, 5, 18)
    assert not bpy.context.preferences.filepaths.use_scripts_auto_execute
    if not bpy.data.filepath:
        bpy.ops.wm.open_mainfile(filepath=str(GT), load_ui=False, use_scripts=False)
    assert Path(bpy.data.filepath).resolve() == GT
    return bpy.context.scene


def configure(scene, device, width, height, adaptive=False):
    scene.render.engine = 'CYCLES'
    if device == 'OPTIX':
        prefs = bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type = 'OPTIX'
        devices = prefs.get_devices_for_type('OPTIX')
        for dev in devices:
            dev.use = dev.type == 'OPTIX'
        active = [(d.name, d.type) for d in devices if d.use and d.type == 'OPTIX']
        print('Active devices', active, flush=True)
        if not active:
            raise RuntimeError('No OptiX device available')
        scene.cycles.device = 'GPU'
    else:
        scene.cycles.device = 'CPU'
        scene.render.threads_mode = 'FIXED'
        scene.render.threads = 6
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = 'OPENIMAGEDENOISE'
    scene.cycles.use_adaptive_sampling = adaptive
    scene.cycles.adaptive_threshold = .009
    scene.cycles.adaptive_min_samples = 12 if adaptive else 0
    scene.cycles.max_bounces = 10
    scene.cycles.transmission_bounces = 8
    scene.cycles.sample_clamp_indirect = 4
    scene.cycles.seed = 27
    scene.render.use_stamp = False
    for key in dir(scene.render):
        if key.startswith('use_stamp_') and isinstance(getattr(scene.render, key), bool):
            setattr(scene.render, key, False)
    scene.render.resolution_percentage = 100
    scene.render.resolution_x, scene.render.resolution_y = width, height
    scene.render.pixel_aspect_x = scene.render.pixel_aspect_y = 1
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.image_settings.color_depth = '8'
    scene.render.film_transparent = False
    scene.render.use_file_extension = True
    scene.render.use_border = False
    scene.camera.data.clip_start = .003
    scene.camera.data.clip_end = 20
    scene.camera.data.dof.use_dof = False


def product_objects(scene, graph, names=None):
    for group in scene.collection.children:
        if group.hide_render:
            continue
        for obj in group.objects:
            if obj.type not in ('MESH', 'CURVE') or obj.hide_render:
                continue
            if names is None or obj.name in names:
                yield obj.evaluated_get(graph)


def place(cam, direction, target, span, distance=1.24):
    direction = direction.normalized()
    cam.rotation_euler = (-direction).to_track_quat('-Z', 'Y').to_euler()
    cam.location = target + distance * direction
    cam.data.ortho_scale = span


def frame_product(scene, direction, graph):
    # Project the actual surfaces, including the evaluated sweep of every curve.
    rot = (-direction).to_track_quat('-Z', 'Y')
    points = []
    for ob in product_objects(scene, graph):
        try:
            me = ob.to_mesh()
            points.extend(ob.matrix_world @ v.co for v in me.vertices)
        finally:
            ob.to_mesh_clear()
    bounds = np.asarray(points, dtype=np.float64) @ np.asarray(rot.to_matrix())
    assert np.isfinite(bounds).all()
    extent = np.ptp(bounds, axis=0)
    target = rot @ Vector((bounds.min(axis=0) + bounds.max(axis=0)) * .5)
    span = max(extent[:2]) / .825
    margins = .5 - extent[:2] / (2 * span)
    assert .65 < span < .85 and min(margins) >= .08 and max(margins) <= .12
    place(scene.camera, direction, target, span)
    print('extent m', np.round(extent[:2], 5), 'side margins % X Y',
          np.round(100 * margins, 3), flush=True)


def optics_cards(scene, p):
    """Temporary narrow reflections for the enamel and glass in the upward macro."""
    cards = []
    for loc, target, width, height, power in [
            ((.17, -.235, -.19), (.032, -.045, -.129), .19, .042, 1.25),
            ((.185, .035, -.31), (0, 0, -.168), .015, .103, .23)]:
        data = bpy.data.lights.new('Inspection strip', 'AREA')
        data.shape = 'RECTANGLE'
        data.size, data.size_y, data.energy = width, height, power
        data.color = (.79, .9, 1)
        obj = bpy.data.objects.new('Inspection strip', data)
        scene.collection.objects.link(obj)
        obj.location = p @ Vector(loc)
        obj.rotation_euler = (p @ Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()
        cards.append(obj)
    return cards


def setup_view(scene, index):
    name, frame, vec = VIEWS[index]
    scene.frame_set(frame)
    graph = bpy.context.evaluated_depsgraph_get()
    cam = scene.camera
    cam.data.type = 'ORTHO'
    scene.view_settings.exposure = 0
    d = Vector(vec)
    if index < 4:
        frame_product(scene, d, graph)
    elif index == 4:
        p = scene.objects['Elbow floating plate'].evaluated_get(graph).matrix_world
        place(cam, d, p @ Vector((.008, -.022, .001)), .222)
        scene.view_settings.exposure = .65
    else:
        p = scene.objects['CTRL • Shade'].evaluated_get(graph).matrix_world
        place(cam, p.to_3x3() @ d, p @ Vector((0, 0, -.180)), .222, .265)
        scene.view_settings.exposure = -1.45
        optics_cards(scene, p)
    bpy.context.view_layer.update()
    assert cam.location.z > 0 and np.isfinite(np.asarray(cam.matrix_world)).all()
    print('VIEW', name, 'frame', frame, 'ortho_scale m', round(cam.data.ortho_scale, 6),
          'camera z m', round(cam.location.z, 5), flush=True)


def read_png(path, w, h):
    images = bpy.data.images
    img = images.load(str(path), check_existing=False)
    try:
        assert img.size[:] == (w, h), path.name
        img.colorspace_settings.name = 'Non-Color'
        rgba = np.empty(w * h * 4, dtype=np.float32)
        img.pixels.foreach_get(rgba)
    finally:
        images.remove(img)
    a = rgba.reshape(h, w, 4)
    assert np.isfinite(a).all() and np.std(a[:, :, :3]) > .025, path.name
    print('DECODE', path.name, w, h, 'rgb mean/std', round(float(a[:, :, :3].mean()), 5),
          round(float(a[:, :, :3].std()), 5), flush=True)
    return a


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--draft', action='store_true', help='Default to 640 px, 24 samples')
    args.add_argument('--overwrite', action='store_true')
    args.add_argument('--size', type=int, help='Tile edge in pixels, 256 to 1024')
    args.add_argument('--samples', type=int, help='Cycles samples, 1 to 128')
    args.add_argument('--out', default='work/previews')
    args.add_argument('--sheet', default='previews/six_view_audit.png')
    args.add_argument('--device', choices=['OPTIX', 'CPU'], default='OPTIX')
    opt = args.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
    n = opt.size if opt.size is not None else (640 if opt.draft else 1024)
    samples = opt.samples if opt.samples is not None else (24 if opt.draft else 128)
    if not (256 <= n <= 1024 and 1 <= samples <= 128):
        args.error('Require 256..1024 pixels and 1..128 samples')
    out = (ROOT / opt.out).resolve()
    sheet = (ROOT / opt.sheet).resolve()
    assert out.is_relative_to(ROOT) and sheet.is_relative_to(ROOT) and sheet.suffix == '.png'
    files = [out / (v[0] + '.png') for v in VIEWS]
    assert len(set(files + [sheet])) == 7
    for path in files + [sheet]:
        if path.is_symlink() or (path.exists() and not opt.overwrite):
            args.error('Refusing to replace ' + path.name + ' without --overwrite')
    scene = load_project()
    configure(scene, opt.device, n, n)
    scene.cycles.samples = samples
    out.mkdir(exist_ok=True, parents=True)
    sheet.parent.mkdir(exist_ok=True, parents=True)
    print('Cycles', opt.device, n, samples, 'samples', flush=True)
    pixels = np.ones((n * 2, n * 3, 4), dtype=np.float32)
    for i, path in enumerate(files):
        setup_view(scene, i)
        scene.render.filepath = str(path)
        assert 'FINISHED' in bpy.ops.render.render(write_still=True)
        tile = read_png(path, n, n)
        x, y = i % 3 * n, (1 - i // 3) * n
        pixels[y:y+n, x:x+n] = tile

    # Preserve the display-coded tiles without applying a second view transform.
    img = bpy.data.images.new('Six-view audit', width=3*n, height=2*n, alpha=False, float_buffer=False)
    img.colorspace_settings.name = 'Non-Color'
    img.pixels.foreach_set(pixels.ravel())
    img.filepath_raw = str(sheet)
    img.file_format = 'PNG'
    img.save()
    actual = read_png(sheet, 3*n, 2*n)
    delta = float(np.abs(pixels[:, :, :3] - actual[:, :, :3]).max())
    print('sheet max RGB difference', delta)
    assert delta < 1.1/255
    print('PASS six PNGs + sheet • human inspection pending')


if __name__ == '__main__':
    main()
