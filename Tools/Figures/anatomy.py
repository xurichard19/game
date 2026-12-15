import numpy as np
def read():
    v=[];g={}
    for l in open('Tools/Figures/base.obj'):
        t=l.split()
        if not t:continue
        if t[0]=='v':v.append([float(t[i]) for i in (1,3,2)])
        if t[0]=='g':f=g[t[1]]=[]
        if t[0]=='f':f.append([int(w.split('/')[0])-1 for w in t[1:]])
    v=np.array(v)*[.1,-.1,.1]
    return v,g
def form(male):
    v,g=read()
    for name,w in ([('male-old',.62),('male-young',.38)] if male else [('female-young',1)]):
        a=np.loadtxt('Tools/Figures/'+name+'.target')
        v[a[:,0].astype(int)]+=a[:,[1,3,2]]*[.1,-.1,.1]*w
    v[:,2]-=v[np.unique(g['body']),2].min()
    return v,g
