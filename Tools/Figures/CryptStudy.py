"""Render all twelve resting poses from the saved armature and verify the street loops."""
from pathlib import Path
import bpy as b
from math import pi
from mathutils import Vector as V, Matrix
folder=Path.cwd()/'docs/design/characters'
b.ops.wm.open_mainfile(filepath=str(folder/'HighWynd-Rigged.blend'))
ctx=b.context
scene=ctx.scene

for name in ['Knight','Watchman','Watcher','Sorcerer']:
    rig=b.data.objects[name+" | controls"]
    act=rig.animation_data.action=b.data.actions[name+' | High Wynd']
    scene.frame_set(1)
    start=rig.pose.bones['Root'].head.copy()
    scene.frame_set(185)
    dist=(rig.pose.bones['Root'].head-start).length
    scene.frame_set(int(act.frame_range[1]))
    assert (rig.pose.bones['Root'].head-start).length<.001 and dist>1.65
    print("LOOP",name,act.frame_range[:],round(dist,3),flush=True)
rig=b.data.objects["Benediction | controls"]
skin=b.data.objects["Benediction | bound skin"]
act=rig.animation_data.action=b.data.actions["Benediction | Crypt poses"]
assert len(act.pose_markers)==12
gallery=b.data.scenes.new("Twelve vigils")
def obj(name,data):
    o=b.data.objects.new(name,data)
    gallery.collection.objects.link(o)
    return o
mat=b.data.materials.new("Pale stone")
mat.diffuse_color=(.73,.70,.68,1)
hands=set()
for i,marker in enumerate(sorted(act.pose_markers,key=lambda m:m.frame)):
    scene.frame_set(marker.frame)
    hand=tuple(round(f,3) for side in ['R','L'] for f in rig.pose.bones['Hand.'+side].head)
    hands.add(hand)
    print(marker.frame,marker.name,hand,flush=True)
    g=ctx.evaluated_depsgraph_get()
    mesh=b.data.meshes.new_from_object(skin.evaluated_get(g),depsgraph=g)
    mesh.materials.clear()
    mesh.materials.append(mat)
    stone=obj(marker.name,mesh)
    stone.matrix_world=Matrix.Translation(V(((i%4-1.5)*1.61,0,2.64*(2-i//4))))@Matrix.Rotation(.115,4,'Z')@rig.matrix_world.inverted()@skin.matrix_world
assert len(hands)==12
ctx.window.scene=gallery
cam=gallery.camera=obj("camera",b.data.cameras.new("camera"))
cam.data.type="ORTHO"
cam.data.ortho_scale=7.98
cam.location=(0,-11,3.845)
cam.rotation_euler=(pi/2,0,0)
gallery.world=b.data.worlds.new("Midnight")
gallery.world.color=(.019,.026,.037)
for k,(d,power,rgb) in enumerate([((-.7,-.9,1.44),3.65,(1,.91,.813)),((.5,.5,1),3.6,(.59,.78,1)),((.9,-1.1,.29),.86,(.598,.749,1))]):
    l=obj("light",b.data.lights.new("light",'SUN'))
    l.rotation_euler=V(d).to_track_quat('Z','Y').to_euler()
    l.data.energy=power
    l.data.angle=.34
    l.data.color=rgb
gallery.render.engine="CYCLES"
gallery.cycles.samples=6
gallery.cycles.use_denoising=True
gallery.cycles.max_bounces=2
gallery.render.resolution_x=1680
gallery.render.resolution_y=2000
gallery.render.resolution_percentage=100
gallery.render.filepath=str(folder/'CryptPoses.png')
b.ops.render.render(write_still=True)
