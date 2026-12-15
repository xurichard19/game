"""Refit the finished pursuit sculpture without disturbing the other poses."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import Characters as c
from Teardrops import tears

b=c.b
b.ops.wm.open_mainfile(filepath=str(c.out/'Figures-v4.blend'))
sc=c.sc=b.context.scene
c.col=next(col for col in sc.collection.children if col.name.startswith('II '))
gaze=next(o for o in c.col.objects if o.name.startswith('Gaze'))
c.base=gaze.parent
for obj in list(c.col.objects):
    if obj.name.startswith('Ink |'):
        b.data.objects.remove(obj,do_unlink=True)
tears(gaze)
sc.cycles.device='CPU'
sc.cycles.samples=16
sc.render.use_persistent_data=True
sc.camera=b.data.objects['Lament']
sc.render.resolution_x=1050
sc.render.resolution_y=1120
sc.render.filepath='//Lament-v5.png'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(c.out/'Figures-v5.blend'),compress=True)
for group in sc.collection.children:
    if 'Watchman' in group.name:
        group.hide_render=True
for camera,w,h in [('Lament',1050,1120),('Angels',2220,1380)]:
    sc.camera=b.data.objects[camera]
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.filepath=str(c.out/(camera+'-v5.png'))
    b.ops.render.render(write_still=True)

