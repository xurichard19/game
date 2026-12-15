"""Bake the neutral portrait at the leaning Ripper's head joint for daytime use."""
from pathlib import Path
import sys
import bpy as b

sys.path.insert(0, str(Path(__file__).parent))
import Cast
from Rig import Puppet

figures = Cast.open_cast()
day = figures['ValeWatchman']
night = figures['ValeWatcher']


def gaze(collection):
    return next(o for o in collection.objects if o.name.startswith('Gaze') and o.type == 'EMPTY')


# Rig.py assigns every direct child of Gaze rigidly to Head. The two
# sculpts have the same scale, but their neck positions and tilts differ.
portrait = gaze(day)
lean = gaze(night)
assert abs(portrait.parent.scale.x - lean.parent.scale.x) < 1e-6
joint = Puppet('ValeWatcher').joints['Head']
portrait.matrix_local = lean.matrix_local.copy()
portrait.location -= joint / portrait.parent.scale.x
for part in day.objects:
    if part.type in ('CURVE', 'MESH') and part.parent != portrait:
        part.hide_render = True
b.context.view_layer.update()
assert any(p.name.startswith('Visage') and not p.hide_render for p in portrait.children)
Cast.bake(day, 'ValeVesperFace')
