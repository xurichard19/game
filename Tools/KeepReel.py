"""Assemble the 60 Hz -KeepCloth pass, which captures every fourth frame."""
from pathlib import Path
import sys
import bpy

run = Path(sys.argv[sys.argv.index("--")+1]).resolve()
folder = run / "Saved/Screenshots/WindowsEditor"
shots = [folder / f"Silk{i:03d}.png" for i in range(72)]
for shot in shots:
    if not shot.is_file():
        raise FileNotFoundError(shot)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.view_settings.view_transform = "Standard"
strip = scene.sequence_editor_create().strips.new_image("Pier standards", str(shots[0]), 1, 1)
for shot in shots[1:]:
    strip.elements.append(shot.name)
strip.duration = len(shots)
scene.frame_start, scene.frame_end = 1,len(shots)
render = scene.render
render.fps = 15
render.resolution_percentage = 100
render.resolution_x, render.resolution_y = strip.elements[0].orig_width,strip.elements[0].orig_height
render.image_settings.media_type = 'VIDEO'
render.ffmpeg.format = 'MPEG4'
render.ffmpeg.codec = 'H264'
render.ffmpeg.constant_rate_factor = 'PERC_LOSSLESS'
render.filepath = str(Path(__file__).resolve().parents[1] / "docs/design/keep/Standards.mp4")
render.use_file_extension = False
bpy.ops.render.render(animation=True)
