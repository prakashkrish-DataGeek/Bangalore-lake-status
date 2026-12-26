"""Yearly Jan-Mar surface classes for each major lake. Inputs: sc/*.npy (Sentinel-2 L2A windows)."""
import json,numpy as np,collections,geopandas as g
from concurrent.futures import ProcessPoolExecutor as T
from rasterio.features import rasterize
from rasterio.transform import from_origin
BB=json.load(open('bb.json'));P=json.load(open('pick.json'));TR=from_origin(BB[0],BB[3],10,10)
H,W=round((BB[3]-BB[1])/10),round((BB[2]-BB[0])/10)
VAR={'base':(0,.35),'strict':(.1,.45),'loose':(-.1,.25)}   # water index cut, vegetation index cut
def lakes():return g.read_file('major.gpkg')   # written by kslakes.py
def up(a):return np.repeat(np.repeat(a,2,0),2,1)
def scene(d):
    L=lambda b:np.load(f'sc/{d}_{b}.npy')
    b11,scl=up(L('B11')),up(L('SCL')); bs={b:L(b) for b in('B02','B03','B04','B08')};bs['B11']=b11
    off=1000 if np.percentile(b11[::4,::4][b11[::4,::4]>0],.2)>900 else 0   # some 2022 scenes still carry the +1000 offset
    bad=np.isin(scl,[0,1,3,8,9,10])
    bad|=(bs['B11']==0)&(bs['B08']==0)   # no data; a zero in one band alone is very dark water
    return {k:np.where(bad,np.nan,np.maximum(v.astype('f4')-off,1)) for k,v in bs.items()}
def classes(s):
    nd=lambda a,b:(a-b)/(a+b)
    m,n,v=nd(s['B03'],s['B11']),nd(s['B03'],s['B08']),nd(s['B08'],s['B04']);o={}
    dark=(s['B08']<1000)&(s['B11']<600)   # dark in both infrared bands: water, including algae-green water
    for k,(w,t) in VAR.items():
        c=np.where((m>w)|(n>w)|dark,1,np.where(v>t,2,3)).astype('u1');c[np.isnan(m)]=0;o[k]=c
    return o
def year(y):
    ds=[x['date'] for x in P if x['date'][:4]==y];idx=np.load('idx.npy');n=idx.max()+1
    sc=[scene(d) for d in ds];per={}
    ct=lambda c:np.array([[np.count_nonzero((idx==i)&(c==k)) for k in range(4)] for i in range(0)])
    def cnt(c):return np.bincount(idx.ravel().astype('i8')*4+c.ravel(),minlength=n*4).reshape(n,4)[1:]
    for d,s in zip(ds,sc):per[d]=cnt(classes(s)['base']).tolist()
    med={}
    for b in('B02','B03','B04','B08','B11'):
        a=np.stack([s[b] for s in sc]);a.sort(0);v=(~np.isnan(a)).sum(0);v0=np.maximum(v,1)
        lo=np.take_along_axis(a,((v0-1)//2)[None],0)[0];hi=np.take_along_axis(a,(v0//2)[None],0)[0];med[b]=(lo+hi)/2
    c=classes(med)
    np.save(f'cls_{y}.npy',c['base'])
    np.save(f'rgb_{y}.npy',np.stack([np.nan_to_num(np.clip((med[b]-100)/2300,0,1)**.75*255).astype('u1') for b in('B04','B03','B02')],-1))
    return y,{k:cnt(v).tolist() for k,v in c.items()},per
if __name__=='__main__':
    l=lakes();np.save('idx.npy',rasterize([(q,i+1) for i,q in enumerate(l.geometry)],(H,W),transform=TR,dtype='u1'))
    with T(3) as e:r=list(e.map(year,[str(y) for y in range(2017,2027)]))
    json.dump({y:dict(var=v,scenes=p) for y,v,p in r},open('water.json','w'));print(len(l))
