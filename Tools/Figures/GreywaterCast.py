"""Linked scale sheet for the six Greywater studies.
Run Blender with -b --factory-startup -P Tools/Figures/GreywaterCast.py -- --render
after building ThreeStrangers-v8 and HighWynd-v4. All links are relative.
"""
import sys
from pathlib import Path
import bpy as b

sys.path.insert(0,str(Path.cwd()/'Tools/Figures'))
import Triptych as T

folder=T.ART
path=folder/'GreywaterCast-v4.blend'
sculpt=folder/(T.STEM+'.blend')
wynd=folder/'HighWynd-v4.blend'
b.ops.wm.read_factory_settings(use_empty=True)
b.context.preferences.filepaths.save_version=0
sc=T.sc=b.context.scene
sc.name='Greywater Vale | the six'
sc.unit_settings.system='METRIC'
sc.render.engine='CYCLES'
sc.cycles.samples=20
sc.cycles.use_denoising=True
sc.cycles.denoising_use_gpu=False
sc.cycles.denoiser='OPENIMAGEDENOISE'
sc.cycles.adaptive_threshold=.017
sc.cycles.max_bounces=5
sc.cycles.diffuse_bounces=2
sc.cycles.glossy_bounces=3
sc.cycles.sample_clamp_indirect=4
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=-.53
sc.render.resolution_x,sc.render.resolution_y=T.SCALE_SIZE
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.render.filepath='//'+T.STEM+'-Scale.png'
sc.render.use_single_layer=True
sc.frame_start=sc.frame_end=1

with b.data.libraries.load(str(sculpt),link=False) as (_,data):
    data.collections=['IV   /   Portrait studio']
    data.worlds=['Linen skylight']
T.studio=data.collections[0]
sc.collection.children.link(T.studio)
sc.world=data.worlds[0]
for ob in list(T.studio.objects):
    if ob.type=='CAMERA':b.data.objects.remove(ob,do_unlink=True)
sc.camera=T.scale_camera()

def read(source,names):
    with b.data.libraries.load(str(source),link=True) as (_,dest):
        dest.collections=names
    return dest.collections


trio=read(sculpt,['I   /   Plague Doctor','II   /   Hollow Knight','III   /   Executioner'])
states=read(wynd,['III   The Watchman','IV   The Watchman | Wynd','I   Benediction','II   Lament'])
mage,=read(wynd,[T.MAGE])
fixed=T.group('Permanent cast')
variants=[]
def place(layer,asset,role):
    pivot=next(o for o in asset.all_objects if not o.parent)
    anchor=T.prop(layer,None,(T.CENTERS[role]-pivot.location.x,0,0),asset.name)
    anchor.instance_type='COLLECTION'
    anchor.instance_collection=asset
    anchor.empty_display_size=.09
    print('INSTANCE',anchor.name,asset.library.filepath,flush=True)


for role,col in zip(('doctor','knight','executioner'),trio):place(fixed,col,role)
place(fixed,mage,'mage')
for i,(col,title) in enumerate(zip(states,['Ripper | Day','Ripper | Night','Marble | At rest','Marble | Pursuit'])):
    layer=T.group(title)
    variants.append(layer)
    place(layer,col,'ripper' if i<2 else 'angel')

# View layers select the poses without advancing the linked turntable.
for i,(title,show) in enumerate([('Heights',(0,3)),('Day',(0,2)),('Night',(1,3))]):
    layer=sc.view_layers.new(title) if i else sc.view_layers[0]
    layer.name=title
    for j,col in enumerate(variants):
        layer.layer_collection.children[col.name].exclude=j not in show
for ob in T.studio.objects:
    if ob.type in ('CAMERA','LIGHT'):
        for layer in sc.view_layers:ob.hide_set(True,view_layer=layer)
for screen in b.data.screens:
    for area in screen.areas:
        if area.type!='VIEW_3D':continue
        view=area.spaces.active
        view.overlay.show_overlays=False
        view.shading.color_type='MATERIAL'
        view.shading.show_cavity=True
        view.shading.cavity_type='WORLD'
        view.region_3d.view_perspective='CAMERA'
        view.region_3d.view_distance=7.6
        view.region_3d.view_location=(.31,0,1.37)
        view.region_3d.view_camera_zoom=-3.

b.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=True)
b.ops.wm.open_mainfile(filepath=str(path))
sc=T.sc=b.context.scene
assert len(b.data.libraries)==2
for lib in b.data.libraries:
    print('SOURCE',lib.filepath,flush=True)
    assert lib.filepath.startswith('//') and Path(b.path.abspath(lib.filepath)).is_file()
for layer in sc.view_layers:
    active=[ob for ob in layer.objects if ob.instance_type=='COLLECTION']
    assert len(active)==len(T.CENTERS) and all(ob.instance_collection and len(ob.instance_collection.all_objects)>50 for ob in active)
    assert sum(ob.instance_collection.name==T.MAGE for ob in active)==1
    print('VISIBLE',layer.name,[o.name for o in active],flush=True)
assert b.context.view_layer.name=='Heights'
print('LINKED STUDY PASS',flush=True)
if '--render' in T.args:
    # Background rendering can otherwise trace all three view layers.
    for layer in sc.view_layers:layer.use=layer==b.context.view_layer
    T.render(sc.camera,T.STEM+'-Scale',*T.SCALE_SIZE)
