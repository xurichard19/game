"""Render the fitted sleeves on the saved turntable at three angles."""
import bpy as b
from pathlib import Path
import numpy as np
import sys

art = Path.cwd() / 'docs/design/characters'
tmp = Path.cwd() / 'Saved/Dev/Triptych'
tmp.mkdir(exist_ok=True, parents=True)
draft = '--draft' in sys.argv
b.ops.wm.open_mainfile(filepath=str(art/'ThreeStrangers-v4.blend'))
sc = b.context.scene
doc,knight,headsman,lights,labels = sc.collection.children
knight.hide_render = headsman.hide_render = labels.hide_render = True
root = next(ob for ob in doc.objects if not ob.parent)
camera = sc.camera
camera.rotation_euler = (np.pi/2,0,0)
camera.location = (0,-5,1.309)
camera.data.ortho_scale = 1.44
camera.data.sensor_fit = 'VERTICAL'
root.location.x = 0
sc.cycles.device = 'CPU'
sc.cycles.samples = 4 if draft else 16
sc.render.resolution_percentage = 100
w = 360 if draft else 900
h = int(w*1.58)
sc.render.resolution_x,sc.render.resolution_y = w,h
sc.render.image_settings.file_format = 'OPEN_EXR'
sc.render.image_settings.color_depth = '16'
gap = w//110
sheet = np.full((h,3*w+gap*2,4),(.012,.011,.016,1.),dtype=np.float32)
for i,frame in enumerate((43,232,192)):
    camera.location.x=(.068,0.,-.018)[i]
    sc.frame_set(frame)
    path = tmp / ('Sleeves-%02d.exr'%i)
    sc.render.filepath = str(path)
    b.ops.render.render(write_still=True)
    image = b.data.images.load(str(path))
    p = np.empty(w*h*4,dtype=np.float32)
    image.pixels.foreach_get(p)
    x = i*(w+gap)
    sheet[:,x:x+w] = p.reshape((h,w,4))
    b.data.images.remove(image)
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.render.image_settings.color_depth='8'
image=b.data.images.new('Doctor',sheet.shape[1],sheet.shape[0],alpha=True,float_buffer=True)
image.pixels.foreach_set(sheet.ravel())
image.update()
image.save_render(str((tmp if draft else art)/'ThreeStrangers-v4-Physician.png'),scene=sc)
