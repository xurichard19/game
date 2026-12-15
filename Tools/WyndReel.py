"""Encode the in-engine threshold or sidearm review with its offline mix."""
import bpy
from pathlib import Path
import sys
import wave

project = Path(__file__).resolve().parents[1]
sidearm = "--sidearm" in sys.argv
take = "Knight" if sidearm else "Threshold"
fps = 60 if sidearm else 30
saved = project / "Saved/Dev" / ("Valesidearm" if sidearm else "Valethreshold") / "Saved"
shots = saved / "Screenshots/WindowsEditor"
track = saved / "BouncedWavFiles" / (take + ".wav")
if not track.exists():
    track = project / "Saved/BouncedWavFiles" / (take + ".wav")
assert track.is_file()
frames = [shots / f"{take}{i:03d}.png" for i in range(660 if sidearm else 345)]
assert all(f.is_file() for f in frames)
with wave.open(str(track), "rb") as mix:
    assert abs(mix.getnframes()/mix.getframerate()-len(frames)/fps) < .04, "Check the offline mixer rate"

scene = bpy.context.scene
strips = scene.sequence_editor_create().strips
scene.frame_start = 1
scene.frame_end = len(frames)
scene.view_settings.view_transform = 'Standard'
render = scene.render
render.fps = fps
render.resolution_percentage = 100
first = bpy.data.images.load(str(frames[0]))
render.resolution_x, render.resolution_y = first.size
footage = strips.new_image(take, str(frames[0]), 1, 1)
for frame in frames[1:]:
    footage.elements.append(frame.name)
footage.frame_final_duration = len(frames)
sound = strips.new_sound(take+" Mix", str(track), 2, 1)
sound.volume = 1.8 if sidearm else 2.5
render.image_settings.media_type = 'VIDEO'
render.ffmpeg.format = 'MPEG4'
render.ffmpeg.codec = 'H264'
render.ffmpeg.constant_rate_factor = 'HIGH'
render.ffmpeg.audio_codec = 'AAC'
render.ffmpeg.audio_bitrate = 192
render.filepath = str(project / "docs/views" / ("WyndSidearm.mp4" if sidearm else "WyndWalk.mp4"))
render.use_file_extension = False
bpy.ops.render.render(animation=True)
