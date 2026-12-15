"""Render the four root motion actions from the same angle, 30 frames per second."""
import bpy as b
from math import radians
from pathlib import Path
out=Path.cwd()/'docs/design/characters'
b.ops.wm.open_mainfile(filepath=str(out/'HighWynd-Rigged.blend'))
sc=b.context.scene
for o in sc.objects:
    o.hide_render=True
for n,name in enumerate(['Knight','Sorcerer','Watchman','Watcher']):
    rig=b.data.objects[name+' | controls']
    rig.hide_render=False
    skin=b.data.objects[name+' | bound skin']
    skin.hide_render=False
    rig.animation_data.action=b.data.actions[name+' | High Wynd']
    rig.location=((-4.07 if n==0 else -3.81)+5.30*(n%2),.30,2.65 if n<2 else 0)
    rig.rotation_euler.z=radians(76)
    skin.color=[(.39,.425,.47,1),(.155,.099,.20,1),(.151,.198,.245,1),(.294,.124,.102,1)][n]
    print(name,rig.animation_data.action.name,skin.name,flush=True)
def block(loc,size,color):
    b.ops.mesh.primitive_cube_add(location=loc)
    o=b.context.object
    o.dimensions=size
    o.color=(*color,1.)
    return o
for x in (-2.65,2.65):
    for h in (0,2.65):
        for i in range(10):
            block((x+.504*(i-4.5),-.12,h-.044),(.50,2.18,.088),(.126,.145,.167))
        block((x,-.12,h-.10),(5.04,2.18,.035),(.051,.062,.075))
b.ops.object.camera_add(location=(0,-13.4,3.59),rotation=(radians(84.4),0,0))
sc.camera=b.context.object
sc.camera.data.type='ORTHO'
sc.camera.data.ortho_scale=10.65
sc.render.engine='BLENDER_WORKBENCH'
show=sc.display.shading
show.light='STUDIO'
show.studio_light='paint.sl'
show.color_type='OBJECT'
show.show_shadows=True
show.shadow_intensity=.38
show.show_cavity=True
show.cavity_type='BOTH'
show.cavity_ridge_factor=1.12
show.curvature_ridge_factor=1.28
show.curvature_valley_factor=1.1
show.show_specular_highlight=True
sc.display.render_aa='8'
sc.world=b.data.worlds.new('Slate')
sc.world.color=(.019,.025,.036)
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
r=sc.render
r.film_transparent=False
r.fps=30
r.resolution_x,r.resolution_y=1600,900
r.resolution_percentage=100
sc.frame_start=23
sc.frame_end=397
r.image_settings.media_type='VIDEO'
r.ffmpeg.format='MPEG4'
r.ffmpeg.codec='H264'
r.ffmpeg.constant_rate_factor='HIGH'
r.filepath=str(out/'HighWynd-Footwork.mp4')
r.use_file_extension=False
b.ops.render.render(animation=True)
