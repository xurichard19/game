"""Bake the furnished wing contacts and a tile of fractured stone into one mask.

Run after -KeepPlan with Blender's bundled Python. The three channels follow
the hall, chambers and undercroft respectively. Alpha stores fine fractures.
"""
import csv
from math import cos, sin, radians, tau
from pathlib import Path
from random import Random
import sys
import numpy as np
from KeepContacts import ROOT, bake, save

SIDE = 2048


def plans(filename):
    floors = [[], [], []]
    with Path(filename).open(encoding="utf-8-sig") as plan:
        for floor, model, *values in sorted(csv.reader(plan)):
            x, y, z, yaw, sx, sy, sz = map(float, values)
            if z > 1.43 or abs(y) < 12 and model not in {
                'ValeHouseholdEast','ValeHouseholdWest','ValeKitchen','ValeBakeHouse',
                'ValeButtery','ValeCouncil','ValeAccounts','ValeConstable'
            }:
                continue
            c, s = cos(radians(yaw)), sin(radians(yaw))
            transform = np.array([[sx*c, sx*s], [-sy*s, sy*c]])
            assert model.startswith("Vale") and sz > 0
            floors[int(floor)].append((model[4:], np.array([x,y,z]), (transform,sz)))
    return floors


def fissures():
    # Small mineral splits and a few long branched fractures. Their
    # taper is continuous over tile boundaries. Bake the fine work here
    # instead of evaluating a fracture network in every shaded pixel.
    rng = Random(715904)
    field = np.zeros((SIDE,SIDE),np.float32)
    def split(x,y,angle,length,width,depth):
        left = length
        base = angle
        while left>0:
            step = min(left,rng.uniform(2.2,8.3))
            angle = angle*.85+base*.15+rng.uniform(-.63,.63)
            dx,dy = step*cos(angle),step*sin(angle)
            r = (.27+.84*(left/length)**.56)*width
            n = max(1,round(step/.57))
            points = (np.arange(n)/n)[:,None,None]
            u = x+dx*points
            v = y+dy*points
            span = np.arange(-3,4)
            X = np.rint(u).astype(int)+span[None,None,:]
            Y = np.rint(v).astype(int)+span[None,:,None]
            dist = np.sqrt((X-u)**2+(Y-v)**2)
            value = np.clip(.51+r-dist,0,1)*rng.uniform(.74,1.)
            np.maximum.at(field, (Y%SIDE,X%SIDE), value)
            if depth and left>12 and rng.random()<.104:
                split(x,y,angle+rng.choice((-1,1))*rng.uniform(.51,1.39),
                      left*rng.uniform(.24,.59),width*.66,depth-1)
            x,y,left=x+dx,y+dy,left-step

    for j in range(478):
        split(rng.random()*SIDE,rng.random()*SIDE,rng.random()*tau,
              rng.uniform(60,280) if j<48 else rng.uniform(3,41),
              rng.uniform(.59,1.38) if j<48 else rng.uniform(.21,.72),2 if j<48 else 0)
    return (field*255).round().astype(np.uint8)


if __name__ == '__main__':
    files=plans(sys.argv[1])
    atlas = np.zeros((SIDE,SIDE,4),np.uint8)
    for channel,parts in enumerate(files):
        print('Furniture',channel,len(parts),flush=True)
        bake(atlas[:,:,channel],parts,(-6,-40),(60,80))
    # Prevent texture import from dilating RGB where there is no fracture.
    atlas[:,:,3] = np.maximum(fissures(),1)
    save('HouseContacts.png',atlas)
