import json,os,sys,re,numpy as np,rasterio,collections,urllib.request as u,time
from rasterio.windows import from_bounds
from concurrent.futures import ThreadPoolExecutor as T
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CURL_CA_BUNDLE=os.path.expanduser('~/.ccr/ca-bundle.crt'),GDAL_HTTP_MAX_RETRY='4',GDAL_HTTP_MULTIRANGE='YES',GDAL_HTTP_MERGE_CONSECUTIVE_RANGES='YES')
import geopandas as g
b=g.read_file('corps.gpkg').to_crs(32643).total_bounds
m=lambda v,f:int(f(v/60)*60)
BB=(m(b[0]-300,np.floor),m(b[1]-300,np.floor),m(b[2]+300,np.ceil),m(b[3]+300,np.ceil))
S=json.load(open('scenes.json'));by=collections.defaultdict(dict)
for x in S:
    if 'err' in x or x['cloud']>6 or (x['nodata'] or 0)>5: continue
    d=by[x['date'][:4]]
    # one item per date: prefer reprocessed (highest baseline)
    if x['date'] not in d or x['bl']>d[x['date']]['bl']: d[x['date']]=x
pick=[]
for y in sorted(by):
    v=[by[y][k] for k in sorted(by[y])]
    n=min(6,len(v)); idx=np.unique(np.linspace(0,len(v)-1,n).round().astype(int)); pick+= [v[i] for i in idx]
json.dump(pick,open('pick.json','w'));os.makedirs('sc',exist_ok=True);json.dump(BB,open('bb.json','w'))
B='https://sentinel-cogs.s3.us-west-2.amazonaws.com/'
def rd(a):
    x,bn=a;f=f"sc/{x['date']}_{bn}.npy"
    if os.path.exists(f):return
    with rasterio.open(B+x['p']+f'/{bn}.tif') as s: v=s.read(1,window=from_bounds(*BB,s.transform))
    np.save(f+'.tmp.npy',v);os.replace(f+'.tmp.npy',f)
if __name__=='__main__':
    t=time.time()
    print(BB,len(pick),collections.Counter(x['date'][:4] for x in pick),flush=True)
    with T(16) as e: list(e.map(rd,[(x,bn) for x in pick for bn in('SCL','B11','B03','B04','B08','B02')]))
    print('done',time.time()-t)
