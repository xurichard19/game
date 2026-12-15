"""Encode an in-engine Wynd review with its offline mix."""
import bpy
from pathlib import Path
import sys
import wave

project = Path(__file__).resolve().parents[1]
sidearm = "--sidearm" in sys.argv
primary = "--primary" in sys.argv
take = "Primary" if primary else "Knight" if sidearm else "Threshold"
fps = 60 if sidearm or primary else 30
folder = "Valeprimary" if primary else "Valesidearm" if sidearm else "Valethreshold"
saved = project / "Saved/Dev" / folder / "Saved"
shots = saved / "Screenshots/WindowsEditor"
track = saved / "BouncedWavFiles" / (take + ".wav")
if not track.exists():
    track = project / "Saved/BouncedWavFiles" / (take + ".wav")
assert track.is_file()
if primary:
    import numpy as np
    # Leave travel and the inventory assertions out of the two running shots.
    ranges = [(0,330), (350,434), (562,650)]
    frames = [shots / f"Primary{i:04d}.png" for a,b in ranges for i in range(2*a,2*b)]
    with wave.open(str(track), "rb") as source:
        assert source.getsampwidth()==2 and source.getnchannels()==2
        rate = source.getframerate()
        assert abs(source.getnframes()/rate-650/30) < .04
        signal = np.frombuffer(source.readframes(source.getnframes()), "<i2").reshape(-1,2)
    track = track.with_name("PrimaryCut.wav")
    with wave.open(str(track), "wb") as output:
        output.setparams((2,2,rate,0,"NONE",""))
        for a,b in ranges:
            block = signal[round(a*rate/30):round(b*rate/30)].astype(float)
            fade = np.linspace(0.,1.,rate//60)[:,None]
            block[:len(fade)] *= fade
            block[-len(fade):] *= fade[::-1]
            output.writeframes(np.rint(block).astype("<i2").tobytes())
else:
    frames = [shots / f"{take}{i:03d}.png" for i in range(1080 if sidearm else 345)]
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
sound.volume = 1.65 if primary else 1.8 if sidearm else 2.5
render.image_settings.media_type = 'VIDEO'
render.ffmpeg.format = 'MPEG4'
render.ffmpeg.codec = 'H264'
render.ffmpeg.constant_rate_factor = 'HIGH'
render.ffmpeg.audio_codec = 'AAC'
render.ffmpeg.audio_bitrate = 192
movie = "WyndPrimary.mp4" if primary else "WyndSidearm.mp4" if sidearm else "WyndWalk.mp4"
render.filepath = str(project / "docs/views" / movie)
render.use_file_extension = False
bpy.ops.render.render(animation=True)
