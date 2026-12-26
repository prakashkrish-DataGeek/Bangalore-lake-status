import re,json,urllib.request as u,collections
from concurrent.futures import ThreadPoolExecutor as T
B='https://sentinel-cogs.s3.us-west-2.amazonaws.com/'
def get(p): return u.urlopen(B+p,timeout=40).read().decode()
jobs=[(y,m) for y in range(2017,2027) for m in(1,2,3)]
def ls(a): return re.findall(r'<Prefix>(sentinel-s2-l2a-cogs/43/P/GQ/\d+/\d/S2[^<]*_L2A)/</Prefix>',get('?list-type=2&prefix=sentinel-s2-l2a-cogs/43/P/GQ/%d/%d/&delimiter=/'%a))
def js(p):
    n=p.split('/')[-1]
    try: q=json.loads(get(p+'/'+n+'.json'));r=q['properties'];return dict(p=p,date=r['datetime'][:10],cloud=r.get('eo:cloud_cover'),nodata=r.get('s2:nodata_pixel_percentage',r.get('sentinel:data_coverage')),bl=r.get('s2:processing_baseline'),off=r.get('earthsearch:boa_offset_applied',r.get('sentinel:boa_offset_applied')),orbit=r.get('s2:product_uri','')[33:37])
    except Exception as e: return dict(p=p,err=str(e))
with T(24) as t:
    ps=sum(t.map(ls,jobs),[]); r=list(t.map(js,ps))
json.dump(r,open('scenes.json','w'))
print(len(r),sum('err' in x for x in r))
c=collections.defaultdict(list)
for x in r:
    if 'err' not in x:c[x['date'][:4]].append((round(x['cloud'],1),x['date'],x['bl'],x['off'],x['nodata']and round(x['nodata']),x['p'][-8:]))
for y in sorted(c):print(y,len(c[y]),sorted(c[y])[:14])
