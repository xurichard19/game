"""Drape the keep's cut panels in metres before Blender exports them.

The input is the seamstress's fitted shape. Soft bend constraints preserve
pleats. Pins, the support height and a travel envelope keep cloth clear of
furniture and the walking route. No per-frame cost for these settled meshes.
"""
from math import floor

import numpy as np


def settle(grid, pins, floor=None, slack=.025, drop=.03, wind=(0, 0, 0)):
    """Damped Verlet integration with stretch, shear and bend constraints."""
    ref = np.asarray(grid, dtype=np.float64)
    rows, cols, axes = ref.shape
    fixed = np.asarray(pins, dtype=bool)
    if axes != 3 or min(rows, cols) < 2 or fixed.shape != ref.shape[:2] or not fixed.any():
        raise ValueError("A supported rectangular sheet with an anchor mask is required")
    if not np.isfinite(ref).all() or drop < 0 or slack < 0:
        raise ValueError("Invalid cloth pattern")
    support = None if floor is None else np.broadcast_to(floor, fixed.shape)
    movable = (~fixed).astype(np.float64)
    fabric = ref.copy()
    previous = ref.copy()
    # Independent pairs in each pass, so a projection never depends on
    # iteration order. The longer springs resist folding back on itself.
    constraints = []
    for vi, ui, stiffness, ease in ((0,1,.98,1.), (1,0,.98,.82),
                                    (1,1,.44,.85), (1,-1,.44,.85),
                                    (0,2,.18,0.), (2,0,.18,0.)):
        for offset in range(2*max(vi,ui)):
            if vi:
                v0 = slice(offset, rows-vi, vi*2)
                v1 = slice(offset+vi, rows, vi*2)
                u0 = slice(max(0,-ui), cols-max(0,ui))
                u1 = slice(max(0,ui), cols-max(0,-ui))
            else:
                v0 = v1 = slice(None)
                u0 = slice(offset, cols-ui, ui*2)
                u1 = slice(offset+ui, cols, ui*2)
            a, b = (v0,u0), (v1,u1)
            if not ref[a].size:
                continue
            lengths = np.linalg.norm(ref[a]-ref[b], axis=2, keepdims=True)
            mass = np.maximum(1., movable[a]+movable[b])
            constraints.append((fabric[a],fabric[b],lengths*(1.+slack*ease),
                                (stiffness*movable[a]/mass)[...,None],
                                (stiffness*movable[b]/mass)[...,None]))
    # Seed compression out of plane even on a flat, perfectly square cut.
    j, i = np.indices(fixed.shape)
    normals = np.cross(np.gradient(ref,axis=0),np.gradient(ref,axis=1))
    normals /= np.maximum(1.e-10,np.linalg.norm(normals,axis=2,keepdims=True))
    wave = np.sin(.87*i+.56*j)*np.cos(.41*i-.71*j)
    fabric += normals*(wave*min(.001,drop*.06)*movable)[...,None]
    gravity = np.array([0.,0.,-9.81])
    force = np.asarray(wind,dtype=np.float64)
    pressure = np.sum(normals*force,axis=2)*(1.+.16*wave)
    acceleration = gravity+normals*pressure[...,None]
    # Keep views into the same particle array throughout the solve.
    for frame in range(36):
        velocity = (fabric-previous)*(.88 if frame<25 else .54)
        previous[:] = fabric
        fabric += (velocity+acceleration/(85.*85.))*movable[...,None]
        for _ in range(4):
            for a,b,rest,wa,wb in constraints:
                d = b-a
                length = np.sqrt(np.einsum('ijk,ijk->ij',d,d)[...,None]+1.e-16)
                correction = d*(1.-rest/length)
                a += correction*wa
                b -= correction*wb
            travel = fabric-ref
            distance = np.linalg.norm(travel,axis=2,keepdims=True)
            fabric[:] = ref+travel*np.minimum(1.,drop/np.maximum(1.e-10,distance))
            if support is not None:
                fabric[...,2] = np.maximum(fabric[...,2],support)
            fabric[fixed] = ref[fixed]
    if not np.isfinite(fabric).all():
        raise ValueError("Unstable drape")
    return [[tuple(p) for p in row] for row in fabric.tolist()]


def sampler(grid):
    """Bilinear surface for trim, tufting, hems and reverse faces."""
    m,n = len(grid)-1,len(grid[0])-1

    def sample(u,v):
        x,y = min(1.,max(0.,u))*n,min(1.,max(0.,v))*m
        i,j = min(n-1,floor(x)),min(m-1,floor(y))
        a,b = x-i,y-j
        p,q = grid[j][i:i+2]
        r,s = grid[j+1][i:i+2]
        return tuple((1.-b)*(p[k]+(q[k]-p[k])*a)+b*(r[k]+(s[k]-r[k])*a) for k in range(3))
    return sample
