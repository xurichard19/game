"""Localised impact deformation for the knight in the saved Regalia study."""
from math import radians, cos, sin
import numpy as np
import bpy

# Centre, outward direction, half lengths, rake in degrees, inward displacement.
# Dimensions in millimetres, relative to the knight's origin.
_DENTS = [
    ((53,-104,1797),(.6,-.76,.5),25,12,-47,7.6),
    ((70,-106,1773),(.63,-.77,.15),14,8,-47,3.6),
    ((-68,-127,1763),(-.47,-1,.1),16,9,20,4.8),
    ((-83,-114,1660),(-.73,-.68,-.14),24,12,41,6.3),
    ((107,-56,1685),(.84,-.55,-.1),17,10,-15,4.9),
    ((-77,92,1795),(-.73,.63,.42),24,19,17,7.8),
    ((85,-143,1340),(.414,-1,.12),43,22,40,14.8),
    ((54,-163,1312),(.3,-1,.01),18,11,36,5.4),
    ((-117,-115,1357),(-.56,-.86,.2),28,17,-53,9.1),
    ((-97,-130,1384),(-.4,-.95,.3),14,11,-51,5.2),
    ((-74,-136,1194),(-.37,-1,-.27),31,17,17,9.8),
    ((129,-78,1166),(.72,-.64,-.22),20,12,62,6.7),
    ((-22,-163,1402),(-.23,-.93,.25),19,14,-24,6.1),
    ((45,122,1310),(.17,1,.1),43,23,56,12),
    ((-104,108,1261),(-.39,.97,-.12),23,18,15,7.9),
    ((-254,-125,1499),(-.14,-1,.48),34,18,49,13.5),
    ((-229,-98,1537),(.04,-.76,.72),20,12,54,6.3),
    ((-351,-27,1443),(-1,-.22,-.1),25,19,-10,11),
    ((-284,-115,1357),(-.19,-.97,-.2),19,12,10,7.8),
    ((319,-84,1493),(.73,-.67,.37),35,19,27,12.6),
    ((341,-46,1385),(.9,-.47,-.19),26,12,62,8.9),
    ((219,-140,1422),(0,-1,-.35),16,14,-25,7.4),
    ((242,124,1463),(.13,.99,.2),31,14,-49,9.8),
    ((-310,93,1497),(-.62,.73,.32),22,16,20,7.6),
    ((109,-144,994),(.43,-.87,-.28),24,16,22,9.3),
    ((-151,-158,873),(-.66,-.83,-.18),24,16,-62,8.1),
    ((81,-206,810),(.23,-1,-.38),18,12,-17,7.9),
    ((344,-90,1185),(.48,-.9,.12),24,13,-30,8),
    ((-380,-41,1171),(-.95,-.26,0),21,14,-51,8.7),
    ((-166,-111,682),(-.51,-1,0),27,16,72,8),
    ((171,-110,525),(.33,-1,-.14),22,16,32,8.9),
    ((-194,-97,542),(-.56,-.79,.27),19,14,8,6.5),
    ((-201,-53,305),(-.81,-.59,-.14),34,13,-28,7.5),
    ((185,-53,386),(.53,-.91,.2),22,11,63,5.9),
]


def _field():
    for center,normal,a,b,rake,depth in _DENTS:
        n=np.asarray(normal)/np.linalg.norm(normal)
        t=np.array([-n[1],n[0],0])
        t/=np.linalg.norm(t)
        angle=radians(rake)
        long=t*cos(angle)+np.cross(n,t)*sin(angle)
        short=np.cross(n,long)
        yield np.asarray(center),n,long/a,short/b,depth,max(66,2.7*a)


def _deform(p,field):
    lo,hi=p.min(axis=0),p.max(axis=0)
    out=p.copy()
    for c,n,long,short,d,r in field:
        if np.any(c+r<lo) or np.any(c-r>hi):
            continue
        ix=np.where((abs(p[:,2]-c[2])<r)&(abs(p[:,0]-c[0])<r)&(abs(p[:,1]-c[1])<r))[0]
        if not len(ix):
            continue
        q=p[ix]-c
        x,y,z=q@long,q@short,q@n
        # Glancing blow. One lip rolls back further than the other and
        # the crease wanders near the trailing edge of the indentation.
        y+=.13*np.sin(3*x+.22*y)+.068*np.sin(4*y+1.5*x)
        x*=1+.14*np.tanh(x)+.056*np.sin(4*y)
        radius=np.sqrt(x*x+y*y)
        sink=.74*np.exp(-1.32*radius**2)+.26*np.exp(-2*x*x-7*y*y)
        rim=(.13+.055*np.sin(4*x)+.06*np.tanh(y))*np.exp(-((radius-1.27)/.36)**2)
        falloff=np.exp(-(z/36)**4)
        out[ix]+=(d*(rim-sink)*falloff)[:,None]*n
    return out


def batter(knight):
    """Bend the plates and their trim together, leaving object pivots intact."""
    bpy.context.view_layer.update()
    inv=knight.matrix_world.inverted()
    field=list(_field())
    for ob in knight.children_recursive:
        if ob.type not in {'MESH','CURVE'}:
            continue
        if ob.data.users>1:
            ob.data=ob.data.copy()
        mat=inv@ob.matrix_world
        transform=np.asarray(mat)
        back=np.asarray(mat.inverted())
        if ob.type=='MESH':
            parts=[(ob.data.vertices,3)]
        else:
            parts=[(s.points,4) for s in ob.data.splines]
        for points,width in parts:
            if not len(points):
                continue
            co=np.empty((len(points),width),dtype=np.float32)
            points.foreach_get('co',co.ravel())
            world=co[:,:3]@transform[:3,:3].T+transform[:3,3]
            shift=_deform(world*1000,field)-world*1000
            if np.max(abs(shift))<.0001:
                continue
            co[:,:3]+=(shift*.001)@back[:3,:3].T
            points.foreach_set('co',co.ravel())
        if ob.type=='MESH':
            ob.data.update()
    bpy.context.view_layer.update()
