"""Re-proportion the two full-size sculpts in their own local frames."""
import bpy as b
import numpy as np
from pathlib import Path
from mathutils import Vector
out=Path.cwd()/'docs/design/characters'
b.ops.wm.open_mainfile(filepath=str(out/'Roadworn.blend'))
sc=b.context.scene
b.context.preferences.filepaths.save_version=0

def lengthen(root,gain):
    # Lift the shoulders and translate the head as a unit. Retain the shoe
    # lasts, knee caps and the width of every plate and rivet.
    inv=root.matrix_world.inverted()
    def lift(z):
        return gain*(.33*np.clip((z-.14)/.315,0,1)+.42*np.clip((z-.609)/.397,0,1)+.25*np.clip((z-1.087)/.358,0,1))
    for o in root.children_recursive:
        if o.type not in ('MESH','CURVE'):continue
        if o.parent!=root:continue
        m=inv@o.matrix_world
        if o.location.length>.0001:
            o.location.z+=float(lift(m.translation.z))
            continue
        data=[(o.data.vertices,3)] if o.type=='MESH' else [(s.points,4) for s in o.data.splines]
        for vs,n in data:
            coords=np.empty((len(vs),n),'f')
            vs.foreach_get('co',coords.ravel())
            coords[:,2]+=lift(coords[:,2])
            vs.foreach_set('co',coords.ravel())
        if o.type=='MESH':o.data.update()
    for o in root.children:
        if o.type=='EMPTY':o.location.z+=float(lift(o.location.z))
    root['Added height (m)']=gain

lengthen(b.data.objects['I   Knight'],.106)
lengthen(b.data.objects['II   Sorcerer'],.123)
# Invert the vertical re-proportioning when reading the packed scratch map.
ng=b.data.node_groups['Greywater | mud, oxide and abrasion']
n=ng.nodes
z=next(i for i in n if i.type=='SEPXYZ').outputs[2]
add=next(link.to_node for link in z.links if link.to_node.operation=='ADD')
def op(kind,left,right,i,j):
    a=n.new('ShaderNodeMath');a.operation=kind;a.location=(-3690+i*190,-1420-j*222)
    ng.links.new(left,a.inputs[0])
    if isinstance(right,float):a.inputs[1].default_value=right
    else:ng.links.new(right,a.inputs[1])
    return a.outputs[0]
now=z
for j,(a,d,q) in enumerate([(.14,.315,.33),(.609,.397,.42),(1.087,.358,.25)]):
    m=op('SUBTRACT',now,a,j*4,j)
    frac=op('DIVIDE',m,d+q*.106,j*4+1,j);frac.node.use_clamp=True
    now=op('SUBTRACT',now,op('MULTIPLY',frac,q*.106,j*4+2,j),j*4+3,j)
ng.links.new(now,add.inputs[0])
for cam in [o for o in sc.objects if o.type=='CAMERA']:
    wide=cam.name in ['Field plate','Regalia']
    cam.location.z+=.058 if wide else .106
    cam.data.lens*=.944 if wide else .965
sc.camera=b.data.objects['Regalia']
sc.render.filepath='//Stature.png'
sc.render.resolution_x=1768;sc.render.resolution_y=1632
sc.cycles.samples=16
b.ops.wm.save_as_mainfile(filepath=str(out/'Stature.blend'),compress=True)
b.ops.render.render(write_still=True)

