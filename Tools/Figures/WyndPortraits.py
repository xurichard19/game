"""Build the updated High Wynd study from the existing packed sculpts.
From the project root use Blender -b -P Tools/Figures/WyndPortraits.py
with optional -- --render --portraits --costumes --wings --lean. Use --stills-only
to reuse the saved study or --draft to write small proofs into Saved.
"""
import sys
from pathlib import Path
import bpy as b
from mathutils import Vector as V

HOME=Path.cwd()
sys.path.insert(0,str(HOME/'Tools/Figures'))
import Triptych as studio
import WatchmanFinish
import LamentFinish

args=studio.args
art=studio.ART
dest=HOME/'Saved/Dev/Witness8'
dest.mkdir(parents=True,exist_ok=True)
out=dest if studio.draft else art
stem='HighWynd-v4'
blend=out/(stem+'.blend')
reopen='--stills-only' in args
b.ops.wm.open_mainfile(filepath=str(art/(stem+'.blend') if reopen else art/'HighWynd.blend'))
sc=b.context.scene
b.context.preferences.filepaths.save_version=0
models={ob['Model']:(col,ob) for col in sc.collection.children for ob in col.objects if 'Model' in ob}
assert len(models)==6
sc.cycles.device='CPU'
sc.cycles.denoiser='OPENIMAGEDENOISE'
sc.cycles.denoising_use_gpu=False
sc.cycles.use_denoising=True
sc.cycles.samples=32
sc.cycles.adaptive_threshold=.013
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_depth='8'
sc.render.image_settings.color_mode='RGB'
sc.render.filepath='//'+stem+'.png'
sc.render.resolution_x,sc.render.resolution_y=3600,1350
angels=['ValeBenediction','ValeLament']
watch=['ValeWatchman','ValeWatcher']

def check(col,key):
    lo,hi,n=studio.extent(col)
    print('BOUNDS',key,lo.round(5),hi.round(5),n,flush=True)
    return lo[2],hi[2]


if not reopen:
    for key in angels+watch:
        col,root=models[key]
        col.hide_render=False
        print('REFINING',key,flush=True)
        (LamentFinish if key in angels else WatchmanFinish).refine(col,root)
        studio.inspect_meshes(col)
    # The new groom and stone carving change peak height by a few mm.
    # Use a single height correction per pair, preserving the crouch.
    for pair,height in [(angels,2.40),(watch,1.95)]:
        for i,key in enumerate(pair):
            col,root=models[key]
            bottom,top=check(col,key)
            if i==0:factor=height/(top-bottom)
            root.scale*=factor
            root.location.z=(root.location.z-bottom)*factor
            root['Preview pose']=('At rest','In pursuit','Day','Night')[(angels+watch).index(key)]
            root['Standing height (m)']=height
    for tex in b.data.images:
        if tex.source=='FILE' and tex.users and not tex.packed_file:tex.pack()
    b.context.view_layer.update()
    b.ops.wm.save_as_mainfile(filepath=str(blend),compress=True)

if '--verify' in args:
    assert not list(b.data.libraries)
    assert not [i for i in b.data.images if i.source=='FILE' and not i.packed_file and i.users]
    for key in angels+watch:
        col,root=models[key]
        lo,hi=check(col,key)
        assert abs(lo)<.0005
        if key in (angels[0],watch[0]):assert abs(hi-root['Standing height (m)'])<.0005
        assert all(o==root or o in root.children_recursive for o in col.all_objects)
        assert len([o for o in col.objects if o.name.startswith('Visage')])==1
    import WatchmanPose
    WatchmanPose.verify(*models['ValeWatcher'],b.context.evaluated_depsgraph_get())
    print('WYND CHECK PASS',flush=True)

sc.cycles.samples=5 if studio.draft else (12 if studio.proof else 18)
sc.cycles.max_bounces=5
sc.cycles.diffuse_bounces=2
sc.cycles.glossy_bounces=3
sc.cycles.sample_clamp_indirect=4
sc.render.use_persistent_data=False
studio.sc=sc
studio.TMP=dest
studio.dest=out
studio.STEM=stem
if '--render' in args:
    studio.render(sc.camera,stem,*((1392,522) if studio.draft else (3600,1350)))

def studio_setup():
    # Everything from here on is confined to the temporary photography scene.
    for ob in sc.collection.objects:ob.hide_render=True
    for col in sc.collection.children:col.hide_render=True
    sc.world=b.data.worlds.new('Greywater morning')
    sc.world.color=(.095,.112,.132)
    sc.render.film_transparent=False
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=-.49
    studio.studio=studio.group('Study lights')
    studio.captions=studio.group('Study type')
    studio.atmosphere()
    studio.studio.objects['Linen'].location.z=.12
    cloth=studio.studio.objects['Linen'].active_material
    cloth.node_tree.nodes.get('Emission').inputs['Strength'].default_value=.347
    aim=(0,-.12,1.79)
    studio.light('Window',(-1.49,-1.85,3.32),aim,183,1.19,1.54,(1.,.85,.733))
    studio.light('Cloud',(1.83,-1.56,2.31),aim,45,1.45,1.85,(.72,.84,1.))
    studio.light('Silver edge',(1.26,.854,3.32),aim,210,.72,1.37,(.68,.8,1.))
    studio.light('Oak door',(-1.682,.464,2.13),aim,79,.62,1.65,(1.,.653,.424))
    studio.light('Catchlight',(.24,-2.17,1.45),aim,6,.25,1.02,(1.,.873,.72))
    studio.light('Bounce',(-.53,-1.95,1.72),(0,0,.68),31,1.34,.83,(.767,.835,1.))

def views(pair,kind):
    for i,key in enumerate(pair):
        col,root=models[key]
        col.hide_render=False
        root.location.x=0.
        root.rotation_euler.z=0.
        b.context.view_layer.update()
        face=next(o for o in col.objects if o.name.startswith('Visage'))
        matrix=face.parent.matrix_world
        if kind=='Watchman':
            look=matrix@V((0,-.073,-.039))
            pos=look+V((.102 if i else .522,-2.23,.046))
            size=.482
        elif kind=='Vigil':
            look=face.matrix_world@V((0,-.085,-.018))
            pos=face.matrix_world@V((.034 if i else .455,-2.53,.071))
            size=.526
        elif kind=='Habits':
            look=V((-.148*i,-.062,1.353))
            pos=look+V((-.233 if i else .615,-3.45,.11))
            size=1.348
        elif kind=='Wings':
            look=V((0,-.019,1.268))
            pos=look+V((-.13 if i else .474,-4.35,.096))
            size=2.757
        else:
            raise ValueError(kind)
        yield studio.camera(key+' | '+kind,pos,look,size)
        col.hide_render=True


def pair(subjects,title,aspect):
    it=views(subjects,title)
    studio.details(it,title,aspect,2)


def lean():
    col,root=models['ValeWatcher']
    col.hide_render=False
    root.location.x=root.rotation_euler.z=0.
    yield studio.camera('Watchman | Stance',(.87,-4.,1.38),(-.075,-.08,.958),2.044)
    for ob in col.objects:
        if ob.name.startswith('Jamb'):
            ob.hide_render=ob.hide_viewport=False
            ob.hide_set(False)
    yield studio.camera('Watchman | Around the corner',(.012,-2.46,1.511),(-.233,-.28,1.547),.845)
    studio.studio.objects['Linen'].rotation_euler.z=-.953
    yield studio.camera('Watchman | Contact',(-3.29,-2.28,1.446),(-.161,-.181,1.344),1.245)
    studio.studio.objects['Linen'].rotation_euler.z=0.
    col.hide_render=True


if set(args).intersection({'--lean','--portraits','--watchman','--costumes','--wings','--vigil'}):
    studio_setup()
    if '--portraits' in args or '--watchman' in args:pair(watch,'Watchman',1.083)
    if '--portraits' in args or '--vigil' in args:pair(angels,'Vigil',1.083)
    if '--costumes' in args:pair(watch,'Habits',1.31)
    if '--wings' in args:pair(angels,'Wings',1.19)
    if '--lean' in args:studio.details(lean(),'Lean',1.46,3)
