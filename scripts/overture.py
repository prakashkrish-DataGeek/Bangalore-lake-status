import os,sys,time,pyarrow.dataset as ds,pyarrow.fs as pf,pyarrow.compute as pc,geopandas as gpd,shapely
theme,typ,out=sys.argv[1:4]
W,S,E,N=77.35,12.75,77.90,13.25
kw=dict(anonymous=True,region='us-west-2')
p=os.environ.get('HTTPS_PROXY')
if p: kw['proxy_options']=p
try: s=pf.S3FileSystem(tls_ca_file_path=os.path.expanduser('~/.ccr/ca-bundle.crt'),**kw)
except TypeError: s=pf.S3FileSystem(**kw)
t=time.time()
d=ds.dataset(f'overturemaps-us-west-2/release/2026-12-16.0/theme={theme}/type={typ}/',filesystem=s)
f=(pc.field('bbox','xmin')<E)&(pc.field('bbox','xmax')>W)&(pc.field('bbox','ymin')<N)&(pc.field('bbox','ymax')>S)
cols=[c for c in ['id','names','subtype','class','geometry','sources','is_intermittent','is_salt'] if c in d.schema.names]
tb=d.to_table(columns=cols,filter=f)
df=tb.to_pandas()
g=gpd.GeoDataFrame(df.drop(columns='geometry'),geometry=shapely.from_wkb(df.geometry.values),crs=4326)
g['name']=[ (n or {}).get('primary') if isinstance(n,dict) else None for n in g.get('names',[None]*len(g))]
g['src']=[','.join(sorted({x['dataset'] for x in s})) for s in g['sources']]
g=g.drop(columns=[c for c in ['names','sources'] if c in g])
g.to_file(out,driver='GPKG');print(typ,len(g),round(time.time()-t))
