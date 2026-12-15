"""Encode the two real-time camera passes from Play.cmd castreel."""
from pathlib import Path
import bpy as b

root = Path.cwd()
source = root / 'Saved/Dev/Valecastreel/Saved/Screenshots/WindowsEditor'
frames = [source / f'WyndFigures{i:03d}.png' for i in range(660)]
assert all(f.is_file() for f in frames)
b.ops.wm.read_factory_settings(use_empty=True)
scene = b.context.scene
scene.frame_start = 1
scene.frame_end = len(frames)
scene.view_settings.view_transform = 'Standard'
strip = scene.sequence_editor_create().strips.new_image('High Wynd and Orra', str(frames[0]), 1, 1)
for path in frames[1:]:
    strip.elements.append(path.name)
strip.frame_final_duration = len(frames)
r = scene.render
r.fps = 30
r.resolution_percentage = 100
r.resolution_x, r.resolution_y = b.data.images.load(str(frames[0])).size
r.image_settings.media_type = 'VIDEO'
r.ffmpeg.format = 'MPEG4'
r.ffmpeg.codec = 'H264'
r.ffmpeg.constant_rate_factor = 'HIGH'
r.filepath = str(root / 'docs/design/characters/HighWynd-Motion.mp4')
r.use_file_extension = False
b.ops.render.render(animation=True)
