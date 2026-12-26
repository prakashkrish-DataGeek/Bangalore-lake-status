import json,numpy as np,fetch as F,analyse as A,shutil
from concurrent.futures import ThreadPoolExecutor as T
L=[x for x in json.load(open('late.json')) if x['p'].endswith(('20261029_1_L2A','20261123_0_L2A','20261223_0_L2A'))]
with T(12) as e:list(e.map(F.rd,[(x,b) for x in L for b in('SCL','B11','B03','B04','B08','B02')]))
idx=np.load('idx.npy');n=int(idx.max())+1;o={}
for x in L:
    s=A.scene(x['date']);c=A.classes(s)['base'];o[x['date']]=np.bincount(idx.ravel().astype('i8')*4+c.ravel(),minlength=n*4).reshape(n,4)[1:].tolist()
    if x['date']=='2026-11-23':
        np.save('cls_late.npy',c);np.save('rgb_late.npy',np.stack([np.nan_to_num(np.clip((s[b]-100)/2300,0,1)**.75*255).astype('u1') for b in('B04','B03','B02')],-1))
json.dump(o,open('latew.json','w'))
import geopandas as g
for i,nm in enumerate(g.read_file('major.gpkg').name):print(nm[:18],[f"{100*v[i][1]/max(1,sum(v[i][1:])):.0f}/{100*v[i][2]/max(1,sum(v[i][1:])):.0f}" for v in o.values()],end=' | ')
