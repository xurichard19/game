"""Run with a Figures study open in background mode. Leaves the studio untouched."""
import bpy as b
from pathlib import Path
from mathutils import Vector

sc=b.context.scene
for o in sc.objects:
    if o.type=='LIGHT':o.hide_render=True
for col in sc.collection.children:
    col.hide_render=not col.name.startswith('II ')
sc.world.color=(.007,.012,.021)
def aim(o,target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def source(position,colour,watts,diameter):
    b.ops.object.light_add(type='AREA',location=position)
    o=b.context.object
    o.data.energy=watts;o.data.size=diameter;o.data.shape='DISK';o.data.color=colour
    aim(o,(.15,-.39,1.2))

source((-.83,.26,2.45),(.46,.66,1),93,.89)
source((.87,-1.19,1.96),(.52,.73,1),19,.54)
source((-.53,-1.027,.94),(1,.426,.157),6,.18)
source((1.055,.63,1.30),(.49,.62,.96),24,.54)
cam=sc.camera=b.data.objects['Lament']
cam.location=(.051,-2.23,1.155)
aim(cam,(.165,-.52,1.143))
cam.data.lens=61
cam.data.dof.use_dof=True
cam.data.dof.focus_distance=(cam.location-Vector((.186,-.571,1.245))).length
cam.data.dof.aperture_fstop=4.5
sc.cycles.samples=18
sc.render.resolution_x=1600;sc.render.resolution_y=1000
filename='Vigil-v4.png' if 'Grin' in b.data.objects else 'Vigil.png'
if Path(b.data.filepath).stem=='Figures-v5':filename='Vigil-v5.png'
sc.render.filepath=str(Path.cwd()/'docs/design/characters'/filename)
b.ops.render.render(write_still=True)
