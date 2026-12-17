"""Encode castreel, stairreel (--stairs), vespercheck (--vesper) or GuardStudy (--guard, optionally --sprint)."""
from pathlib import Path
import sys
import bpy as b

root = Path.cwd()
if '--guard' in sys.argv:
    run, prefix, count, title = 'Yard/Watch', 'Watch', 360, 'CourtWatch'
    if '--sprint' in sys.argv:
        run, title = 'Yard/TurnRun', 'CourtSprint'
elif '--vesper' in sys.argv:
    run, prefix, count, title = 'Valevespercheck', 'Vesper', 300, 'VesperClose'
elif '--stairs' in sys.argv:
    run, prefix, count, title = 'Valestairreel', 'WyndSteps', 510, 'HighWynd-Stairs'
else:
    run, prefix, count, title = 'Valecastreel', 'WyndFigures', 660, 'HighWynd-Motion'
source = root / 'Saved/Dev' / run / 'Saved/Screenshots/WindowsEditor'
frames = [source / f'{prefix}{i:03d}.png' for i in range(count)]
assert all(f.is_file() for f in frames)
b.ops.wm.read_factory_settings(use_empty=True)
scene = b.context.scene
scene.frame_start = 1
scene.frame_end = len(frames)
scene.view_settings.view_transform = 'Standard'
strip = scene.sequence_editor_create().strips.new_image(title, str(frames[0]), 1, 1)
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
if '--guard' in sys.argv and '--audio' in sys.argv:
    import wave
    mix = source.parents[1] / 'BouncedWavFiles' / (title + '.wav')
    if not mix.is_file():
        mix = root / 'Saved/BouncedWavFiles' / (title + '.wav')
    with wave.open(str(mix), 'rb') as sound:
        assert abs(sound.getnframes()/sound.getframerate()-count/r.fps) < .04
        assert sound.getnchannels() == 2
    scene.sequence_editor.strips.new_sound(title+' Mix', str(mix), 2, 1)
    r.ffmpeg.audio_codec = 'AAC'
    r.ffmpeg.audio_bitrate = 192
r.filepath = str(root / f'docs/design/characters/{title}.mp4')
r.use_file_extension = False
b.ops.render.render(animation=True)
