"""Lamp and moonlight check for the two complete studies. No scene writes."""
import bpy as b,sys,random
from mathutils import Vector as V
from pathlib import Path
sc=b.context.scene
sc.world.color=(.009,.014,.022)
for o in sc.objects:
    if o.type=='LIGHT':o.hide_render=True
def aim(o,target):
    o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler()
def source(name,loc,colour,watts,w,h,target):
    b.ops.object.light_add(type='AREA',location=loc)
    o=b.context.object
    o.name=name;o.data.energy=watts;o.data.color=colour
    o.data.shape='RECTANGLE';o.data.size=w;o.data.size_y=h
    aim(o,target)

knight=b.data.objects['I   Knight']
knight.location.x=-.462
knight.rotation_euler.z=.523
sorcerer=b.data.objects['II   Sorcerer']
sorcerer.location=(.456,.049,0)
sorcerer.rotation_euler.z=-.034
blue=(.42,.667,1.)
amber=(1.,.384,.104)
source('Nave',(-1.05,.63,2.78),blue,161,.45,2,(-.3,0,1.56))
source('Open door',(.06,1.53,1.63),(.38,.625,1),109,.43,1.63,(.23,0,1.38))
source('Candlelight',(-.05,-.872,1.28),amber,5,.109,.29,(-.24,0,1.465))
source('South aisle',(-1.88,-.74,1.386),(.98,.377,.153),30,.28,1.17,(-.45,0,1.46))
source('Clerestory',(.96,-.86,2.94),(.60,.748,1.),39,.46,1.41,(.25,0,1.46))
source('Last light',(1.67,.67,1.848),(1,.533,.283),52,.62,1.54,(.63,0,1.44))
source('Twilight',(.22,2.21,1.17),(.294,.511,.83),28,.95,1.36,(.16,3.4,1.65))
source('Fill',(-.24,-2.13,1.892),(.633,.723,.936),15,1.24,1.96,(-.15,0,1.55))
# Small flecks caught in the shaft of light. Keep clear of the face planes.
rng=random.Random(788)
verts=[];faces=[]
for i in range(829):
    x,y,z=rng.uniform(-1.3,1.3),rng.uniform(.36,2.3),rng.uniform(.55,2.66)
    if i%13==0:y=rng.uniform(-1.62,-.54)
    r=rng.uniform(.00023,.00194)
    k=len(verts)
    verts.extend([(x-r,y,z),(x+r*.4,y,z-r*.73),(x+r,y,z+r*.76),(x,y-r,z)])
    faces.extend([tuple(k+j for j in tri) for tri in [(0,1,2),(2,1,3),(0,2,3),(3,1,0)]])
m=b.data.materials.new('Ash');m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.42,.388,.322,1)
d=b.data.meshes.new('Suspended dust');d.from_pydata(verts,[],faces);d.materials.append(m)
sc.collection.objects.link(b.data.objects.new('Dust',d))
cam=sc.camera=b.data.objects['Regalia']
cam.location=(.082,-3.43,1.366)
aim(cam,(-.014,-.08,1.463))
cam.data.lens=62
cam.data.dof.use_dof=True
cam.data.dof.focus_distance=(cam.location-V((.03,-.147,1.594))).length
cam.data.dof.aperture_fstop=4.
sc.render.resolution_x=2048;sc.render.resolution_y=1152
draft='--preview' in sys.argv
sc.render.resolution_percentage=44 if draft else 100
sc.cycles.samples=5 if draft else 26
sc.cycles.device='CPU'
folder=Path.cwd()/('Saved' if draft else 'docs/design/characters')
sc.render.filepath=str(folder/'Nightfall.png')
b.ops.render.render(write_still=True)

