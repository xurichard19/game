"""Render the old and revised headsmen with the same lens, exposure and scale."""
from pathlib import Path

import bpy as b
import numpy as np


def section(obj, z, dg):
    # Intersect the posed arm with a horizontal plane in local metres.
    ev=obj.evaluated_get(dg)
    me=ev.to_mesh()
    v=np.empty((len(me.vertices),3),'f')
    me.vertices.foreach_get('co',v.ravel())
    edge=np.empty((len(me.edges),2),'i')
    me.edges.foreach_get('vertices',edge.ravel())
    attr=me.attributes.get('Arm influence')
    weights=np.ones(len(v),'f')
    if attr:
        attr.data.foreach_get('value',weights)
    low=v[:,2]<z
    i,j=edge[low[edge[:,0]]!=low[edge[:,1]]].T
    t=(z-v[i,2])/(v[j,2]-v[i,2])
    x=v[i,0]+t*(v[j,0]-v[i,0])
    arm=weights[i]+t*(weights[j]-weights[i])
    ev.to_mesh_clear()
    return x[arm>.80]


def take(revision):
    stem='ThreeStrangers-v'+str(revision)
    b.ops.wm.open_mainfile(filepath=str(art/(stem+'.blend')))
    sc=b.context.scene
    doctor,knight,executioner,studio,titles=sc.collection.children
    doctor.hide_render=knight.hide_render=titles.hide_render=True
    root=next(o for o in executioner.objects if not o.parent)
    sc.frame_set(1)
    dg=b.context.evaluated_depsgraph_get()
    skin=[o for o in executioner.objects if o.name.startswith(('HM | Arms |','HM | Anatomy |'))]
    for level in (1.340,1.137):
        xx=np.concatenate([section(o,level,dg) for o in skin])
        widths=[np.ptp(xx[s*xx>0])*root.scale.x for s in (-1,1)]
        print(stem,level,'m, mean arm breadth (mm)',round(1000*np.mean(widths),1),flush=True)
    cam=next(o for o in studio.objects if o.type=='CAMERA' and o.name.startswith('12 '))
    sc.camera=cam
    cam.data.ortho_scale=1.335
    sc.cycles.device='CPU'
    sc.cycles.samples=20
    sc.cycles.denoising_use_gpu=False
    sc.cycles.denoiser='OPENIMAGEDENOISE'
    sc.render.resolution_x,sc.render.resolution_y=W,H
    sc.render.image_settings.file_format='OPEN_EXR'
    sc.render.image_settings.color_depth='16'
    path=tmp/(stem+'-ArmStudy.exr')
    sc.render.filepath=str(path)
    b.ops.render.render(write_still=True)
    img=b.data.images.load(str(path))
    pixels=np.empty((H,W,4),'f')
    img.pixels.foreach_get(pixels.ravel())
    b.data.images.remove(img)
    return pixels


art=Path.cwd()/'docs/design/characters'
tmp=Path.cwd()/'Saved/Dev/Triptych'
tmp.mkdir(exist_ok=True,parents=True)
W,H=1100,1392
sheet=np.full((H,W*2+9,4),(.011,.012,.015,1.),'f')
sheet[:,:W]=take(5)
sheet[:,W+9:]=take(6)
scene=b.context.scene
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_depth='8'
image=b.data.images.new('Executioner comparison',sheet.shape[1],H,alpha=True,float_buffer=True)
image.pixels.foreach_set(sheet.ravel())
image.update()
image.save_render(str(art/'ThreeStrangers-v6-Build.png'),scene=scene)
