"""Read Bruce Hahne's ZYX CMU BVH conversion. Skip the added T pose."""
from pathlib import Path
import numpy as np

def read(path):
    parents={}
    offsets={}
    stack=[]
    with path.open() as stream:
        for line in stream:
            parts=line.split()
            if not parts:continue
            if parts[0]=='MOTION':break
            if parts[0] in ('ROOT','JOINT','End'):
                name=parts[1] if parts[0]!='End' else stack[-1]+'Tip'
                parents[name]=stack[-1] if stack else None
            elif parts[0]=='{':stack.append(name)
            elif parts[0]=='}':stack.pop()
            elif parts[0]=='OFFSET':offsets[name]=np.array(parts[1:],float)
            elif parts[0]=='CHANNELS':
                assert parts[-3:]==['Zrotation','Yrotation','Xrotation']
        frames=int(stream.readline().split()[-1])
        assert abs(120*float(stream.readline().split()[-1])-1)<.001
        data=np.loadtxt(stream)
    assert len(data)==frames
    data=data[1:]
    pos={}
    rot={}
    column=3
    # Left / up / forward to left / back / up
    axes=np.array([[1,0,0],[0,0,-1],[0,1,0]])
    for name,parent in parents.items():
        local=offsets[name]
        pos[name]=pos[parent]+rot[parent]@local if parent else data[:,:3]
        if name.endswith('Tip'):continue
        z,y,x=np.radians(data[:,column:column+3]).T
        column+=3
        cx,cy,cz=np.cos(x),np.cos(y),np.cos(z)
        sx,sy,sz=np.sin(x),np.sin(y),np.sin(z)
        R=np.stack([cz*cy,cz*sy*sx-sz*cx,cz*sy*cx+sz*sx,
                    sz*cy,sz*sy*sx+cz*cx,sz*sy*cx-cz*sx,
                    -sy,cy*sx,cy*cx],axis=1).reshape(-1,3,3)
        rot[name]=rot[parent]@R if parent else R
    assert column==data.shape[1]
    return {name:(p@axes.T)*(.0254/.45) for name,p in pos.items()}, {n:axes@r@axes.T for n,r in rot.items()}


def smooth(v,width):
    radius=int(3*width)
    w=np.exp(-.5*(np.arange(-radius,radius+1)/width)**2)
    return np.apply_along_axis(lambda x:np.convolve(np.pad(x,radius,mode='edge'),w/w.sum(),'valid'),0,v)

def extract(name,first,end,quarter_turns):
    """Store selected metric trajectories and angles, not the source skeleton."""
    p,r=read(Path('Saved/Dev/WalkReference')/(name+'.bvh'))
    rot=np.linalg.matrix_power([[0,-1,0],[1,0,0],[0,0,1]],quarter_turns)
    p={k:smooth(v[first:end]@rot.T,3.1) for k,v in p.items()}
    def bearing(v):
        return np.unwrap(np.arctan2(v[:,1],v[:,0]))
    def inclination(v):
        return np.arcsin(np.clip(v[:,2]/np.linalg.norm(v,axis=1),-1,1))
    def local(v,heading):
        c,s=np.cos(heading),np.sin(heading)
        return np.stack((c*v[:,0]+s*v[:,1],-s*v[:,0]+c*v[:,1],v[:,2]),1)
    lo=p['LeftUpLeg']-p['RightUpLeg']
    hi=p['LeftArm']-p['RightArm']
    h=bearing(lo)
    c=bearing(hi)
    sp=local(p['Spine1']-p['Hips'],c)
    head=smooth(rot@r['Head'][first:end],5.)
    data={'hips':p['Hips'],'facing':smooth(h,18),'pelvis':h,'shoulders':c,
          'roll':inclination(lo),'slope':inclination(hi),'look':bearing(head[:,:,0]),
          'nod':inclination(head[:,:,1]),'lean':sp[:,:2]/np.maximum(.13,sp[:,2:])}
    for side in ('Right','Left'):
        suf=side[0]
        ankle=p[side+'Foot']
        toe=p[side+'ToeBase']-ankle
        data['ankle'+suf]=ankle
        data['toe'+suf]=toe
        data['fore'+suf]=-inclination(toe)
        for joint,a,b in [('upper','Arm','ForeArm'),('lower','ForeArm','Hand')]:
            v=local(p[side+b]-p[side+a],c)
            data[joint+suf]=np.arctan2(v[:,1],-v[:,2])
            data[joint+'Out'+suf]=v[:,0]/np.linalg.norm(v,axis=1)
    return {name+'_'+key:np.asarray(val[::2],'<f4') for key,val in data.items()}

if __name__=='__main__':
    tracks=extract('38_04',0,2010,0)
    tracks.update(extract('36_02',1380,2740,-1))
    np.savez_compressed(Path(__file__).with_name('WalkTakes.npz'),**tracks)

