"""Encode the in-engine threshold review with its own offline sound mix."""
import bpy
from pathlib import Path
import wave

project = Path(__file__).resolve().parents[1]
saved = project / "Saved/Dev/Valethreshold/Saved"
shots = saved / "Screenshots/WindowsEditor"
track = saved / "BouncedWavFiles/Threshold.wav"
if not track.exists():
    track = project / "Saved/BouncedWavFiles/Threshold.wav"
assert track.is_file()
frames = [shots / f"Threshold{i:03d}.png" for i in range(345)]
assert all(f.is_file() for f in frames)
with wave.open(str(track), "rb") as mix:
    assert abs(mix.getnframes()/mix.getframerate()-len(frames)/30) < .04, "Check the offline mixer rate"

scene = bpy.context.scene
strips = scene.sequence_editor_create().strips
scene.frame_start = 1
scene.frame_end = len(frames)
scene.view_settings.view_transform = 'Standard'
render = scene.render
render.fps = 30
render.resolution_percentage = 100
first = bpy.data.images.load(str(frames[0]))
render.resolution_x, render.resolution_y = first.size
footage = strips.new_image("Moon Inn", str(frames[0]), 1, 1)
for frame in frames[1:]:
    footage.elements.append(frame.name)
footage.frame_final_duration = len(frames)
sound = strips.new_sound("Hearth", str(track), 2, 1)
sound.volume = 2.5
render.image_settings.media_type = 'VIDEO'
render.ffmpeg.format = 'MPEG4'
render.ffmpeg.codec = 'H264'
render.ffmpeg.constant_rate_factor = 'HIGH'
render.ffmpeg.audio_codec = 'AAC'
render.ffmpeg.audio_bitrate = 192
render.filepath = str(project / "docs/views/WyndWalk.mp4")
render.use_file_extension = False
bpy.ops.render.render(animation=True)
