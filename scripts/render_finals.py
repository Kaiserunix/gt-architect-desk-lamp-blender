"""Perspective stills and 24 fps image sequence for the articulated lamp.

Use --dry-run for a read-only camera and device check. Use --stills or
--video (or both) after visual approval. From the project directory encode
a completed sequence with

ffmpeg -framerate 24 -start_number 1 -i work/frames/frame_%04d.png -frames:v 120 -c:v libx264 -pix_fmt yuv420p -crf 17 -movflags +faststart previews/desk_lamp_1080p.mp4
"""
import argparse
from math import sin, cos, pi, radians
from pathlib import Path
import struct
import sys
import zlib

import bpy
from mathutils import Vector
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
from render_6views import configure, load_project, optics_cards, product_objects, read_png

WIDTH, HEIGHT = 1920, 1080
ASPECT = WIDTH / HEIGHT
KEYS = (
    ('key_01_hero', 96),
    ('key_02_mechanism', 72),
    ('key_03_optics', 36),
    ('key_04_base_controls', 96),
)
SAMPLES = (1, 24, 48, 72, 96, 120)
ENCODE = next(line for line in __doc__.splitlines() if line.startswith('ffmpeg '))


def arguments():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--stills', action='store_true')
    parser.add_argument('--video', action='store_true')
    parser.add_argument('--dry-run', action='store_true', help='Check every camera, write nothing')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--resume', action='store_true', help='Skip complete PNGs and repair partial files')
    mode.add_argument('--overwrite', action='store_true')
    parser.add_argument('--samples-still', type=int, default=128)
    parser.add_argument('--samples-video', type=int, default=64)
    parser.add_argument('--device', choices=['OPTIX', 'CPU'], default='OPTIX')
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    if not (args.dry_run or args.stills or args.video):
        parser.error('Choose --stills, --video or --dry-run')
    if min(args.samples_still, args.samples_video) < 1:
        parser.error('Sample counts must be positive')
    return args


def valid_png(path):
    """Reject truncated files even if an image loader can recover a partial frame."""
    try:
        with path.open('rb') as stream:
            if stream.read(8) != b'\x89PNG\r\n\x1a\n':
                return False
            have_header = have_pixels = False
            while True:
                size, tag = struct.unpack('>I4s', stream.read(8))
                if size > 64 * 1024 * 1024:
                    return False
                data = stream.read(size)
                crc = struct.unpack('>I', stream.read(4))[0]
                if len(data) != size or zlib.crc32(tag + data) != crc:
                    return False
                if not have_header:
                    if tag != b'IHDR' or struct.unpack('>IIBB', data[:10]) != (WIDTH, HEIGHT, 8, 2):
                        return False
                    have_header = True
                if tag == b'IDAT':
                    have_pixels = True
                if tag == b'IEND':
                    if size or not have_pixels or stream.read(1):
                        return False
                    break
        read_png(path, WIDTH, HEIGHT)
        return True
    except (AssertionError, OSError, RuntimeError, ValueError, struct.error):
        return False


def surface_points(scene, graph, names=None):
    # Batch the world transforms for all evaluated mesh and curve vertices.
    seen, arrays = set(), []
    for ob in product_objects(scene, graph, names):
        seen.add(ob.name)
        try:
            me = ob.to_mesh()
            local = np.empty((len(me.vertices), 3), dtype=np.float32)
            me.vertices.foreach_get('co', local.ravel())
            world = np.asarray(ob.matrix_world)
            arrays.append(local @ world[:3, :3].T + world[:3, 3])
        finally:
            ob.to_mesh_clear()
    if names is not None:
        assert set(names) == seen, set(names) - seen
    points = np.concatenate(arrays)
    assert np.isfinite(points).all()
    return points


def point_camera(scene, target, direction, distance, focus=None):
    cam = scene.camera
    lens = cam.data
    lens.type = 'PERSP'
    lens.sensor_fit = 'HORIZONTAL'
    lens.sensor_width = 36
    lens.shift_x = lens.shift_y = 0
    lens.dof.use_dof = focus is not None
    lens.dof.focus_object = None
    d = Vector(direction).normalized()
    cam.location = Vector(target) + distance * d
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    if focus is not None:
        lens.dof.focus_distance = (cam.location - focus).dot(d)
        lens.dof.aperture_fstop = 5.6
        lens.dof.aperture_blades = 9
    assert cam.location.z > .01
    bpy.context.view_layer.update()


def camera_coordinates(cam, points):
    transform = np.asarray(cam.matrix_world.inverted())
    view = points @ transform[:3, :3].T + transform[:3, 3]
    depth = -view[:, 2]
    assert np.isfinite(view).all() and depth.min() > cam.data.clip_start and depth.max() < cam.data.clip_end
    return view


def fit(cam, points, fill, bias=0):
    view = camera_coordinates(cam, points)
    slopes = view[:, :2] / -view[:, 2:3]
    lo, hi = slopes.min(axis=0), slopes.max(axis=0)
    width = max((hi[0] - lo[0]), (hi[1] - lo[1]) * ASPECT) / fill
    cam.data.lens = cam.data.sensor_width / width
    cam.data.shift_x, cam.data.shift_y = (lo + hi) / (2 * width) + np.array([bias, 0])
    bpy.context.view_layer.update()


def validate(scene, points, label, verbose=True):
    """Project through Blender's actual camera matrix, including lens shifts."""
    cam = scene.camera
    view = camera_coordinates(cam, points)
    graph = bpy.context.evaluated_depsgraph_get()
    proj = np.asarray(cam.calc_matrix_camera(graph, x=WIDTH, y=HEIGHT))
    clip = view @ proj[:2, :3].T + proj[:2, 3]
    uv = .5 + .5 * clip / -view[:, 2:3]
    lo, hi = uv.min(axis=0), uv.max(axis=0)
    margins = np.array([lo[0], 1-hi[0], lo[1], 1-hi[1]])
    assert np.isfinite(margins).all() and margins.min() > .06, (label, margins)
    assert max(hi-lo) >= .69, (label, 'subject too small', hi-lo)
    if verbose:
        print(label, 'frame', scene.frame_current, 'mm', round(cam.data.lens, 2),
              'DOF', round(cam.data.dof.focus_distance, 4) if cam.data.dof.use_dof else 'off',
              'L/R/B/T margins %', np.round(100*margins, 2), flush=True)
    return margins


def still_camera(scene, index):
    name, frame = KEYS[index]
    scene.frame_set(frame)
    scene.view_settings.exposure = 0
    graph = bpy.context.evaluated_depsgraph_get()

    def matrix(key):
        return scene.objects[key].evaluated_get(graph).matrix_world.copy()

    cards = []
    if index == 0:
        points = surface_points(scene, graph)
        # Leave room on the beam side of the composition.
        point_camera(scene, (.045, 0, .274), (-.49, -1, .65), 1.87)
        fit(scene.camera, points, .84, bias=.037)
    elif index == 1:
        names = {'Triangular elbow', 'B1 • wing hub', 'B1 • butterfly -1', 'B1 • butterfly 1',
                 'B1 • stud', 'B1 • thrust washer -1', 'B2 • hex -1', 'B3 • hex -1',
                 'Spring 1 cap', 'Spring 3 foot', 'Upper spring lug'}
        points = surface_points(scene, graph, names)
        p = matrix('Elbow floating plate')
        point_camera(scene, p @ Vector((.002, -.024, .008)), (.27, -1, .26), .43,
                     matrix('B1 • wing hub').translation)
        fit(scene.camera, points, .745, bias=.099)
        scene.view_settings.exposure = .65
    elif index == 2:
        names = {'Spun aluminium bell', 'Rolled brass lip', 'Shoulder piping', 'E27 porcelain',
                 'E27 helical contact', 'Ivory liner', 'Parabolic reflector', 'Coiled tungsten',
                 'A60 clear envelope', 'E27 ferrule'}
        points = surface_points(scene, graph, names)
        p = matrix('CTRL • Shade')
        point_camera(scene, p @ Vector((0, 0, -.178)), p.to_3x3() @ Vector((.12, -.76, -1)), .46)
        fit(scene.camera, points, .855, bias=-.05)
        scene.view_settings.exposure = -1.45
        cards = optics_cards(scene, p)
    else:
        names = {'Cast counterweight', 'Non-slip foot', 'Top enamel inset', 'Dial needle',
                 'Diamond knurled grip', 'Engraved dial scale', 'Toggle stem', 'Switch red tip',
                 'Brass identification plate', 'Cable gland', 'Cable clasp', 'Flex boot 5'}
        points = surface_points(scene, graph, names)
        # Include the textile immediately beyond the strain relief, on the left.
        lead = surface_points(scene, graph, {'Braided power lead'})
        points = np.vstack((points, lead[(lead[:, 0] < -.14) & (lead[:, 1] < .033)]))
        point_camera(scene, (-.022, 0, .026), (-.28, -1, 1.27), .59)
        fit(scene.camera, points, .84)
    validate(scene, points, name)
    return cards


def video_camera(scene, frame):
    scene.frame_set(frame)
    scene.view_settings.exposure = 0
    t = (frame-1) / 119
    azimuth = radians(-32 + 22 * (.5 - .5*cos(t*pi)))
    # Fixed focal length and target avoid oscillation as the arm rises.
    point_camera(scene, (.058, 0, .280), (sin(azimuth), -cos(azimuth), .47), 1.87)
    scene.camera.data.lens = 51.5
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    points = surface_points(scene, graph)
    return validate(scene, points, 'video', frame in SAMPLES)


def main():
    args = arguments()
    scene = load_project()
    assert (scene.frame_start, scene.frame_end, scene.render.fps, scene.render.fps_base) == (1, 120, 24, 1)
    configure(scene, args.device, WIDTH, HEIGHT, adaptive=True)
    print('Cycles', args.device, WIDTH, HEIGHT, '24 fps, AgX Medium High Contrast, OIDN, adaptive',
          'still/video samples', args.samples_still, args.samples_video, flush=True)
    jobs = []
    if args.stills or args.dry_run:
        jobs += [('still', i, ROOT / 'previews' / (name + '.png')) for i, (name, _) in enumerate(KEYS)]
    if args.video or args.dry_run:
        jobs += [('video', i, ROOT / 'work' / 'frames' / f'frame_{i:04d}.png') for i in range(1, 121)]
    if not args.dry_run:
        for _, _, path in jobs:
            if path.is_symlink() or not path.resolve().is_relative_to(ROOT):
                raise ValueError('Unsafe output path ' + path.name)
            if path.exists() and not (args.resume or args.overwrite):
                raise FileExistsError(path.name + ' already exists. Choose --resume or --overwrite.')
    video_margins = []
    skipped = rendered = 0
    for kind, number, path in jobs:
        if not args.dry_run and args.resume and path.is_file() and valid_png(path):
            print('SKIP', path.name, flush=True)
            skipped += 1
            continue
        cards = []
        if kind == 'still':
            scene.cycles.samples = args.samples_still
            cards = still_camera(scene, number)
        else:
            scene.cycles.samples = args.samples_video
            video_margins.append(video_camera(scene, number))
        try:
            if not args.dry_run:
                path.parent.mkdir(parents=True, exist_ok=True)
                scene.render.filepath = str(path)
                if 'FINISHED' not in bpy.ops.render.render(write_still=True) or not valid_png(path):
                    raise RuntimeError('Incomplete PNG ' + path.name)
                rendered += 1
        finally:
            for card in cards:
                light = card.data
                bpy.data.objects.remove(card, do_unlink=True)
                bpy.data.lights.remove(light)
    if video_margins:
        print('22 degree arc', len(video_margins), 'checked, minimum L/R/B/T margins %',
              np.round(100*np.min(video_margins, axis=0), 3))
    if args.dry_run:
        print('PASS dry-run • 4 stills, 120 video frames, no render or save')
    else:
        print('PASS rendered', rendered, 'resumed', skipped)
    if args.video or args.dry_run:
        print('Encode when sequence is complete', ENCODE)


if __name__ == '__main__':
    main()
