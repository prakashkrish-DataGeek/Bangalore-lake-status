import geopandas as g,json,numpy as np,shapely
l=g.read_file('major.gpkg');import pandas as pd
OFF={'Bellandur Lake':890,'Varthur Lake':450,'Hebbal Lake':192,'Nagawara Lake':92,'Ulsoor Lake':124,'Madiwala Lake':270}
slab=lambda a:30 if a>100 else 24 if a>25 else 12
bb=l.to_crs(4326).total_bounds
b=g.read_file('bld.gpkg',bbox=tuple(bb+np.array([-.002,-.002,.002,.002]))).to_crs(32643);b=b[b.geom_type.isin(['Polygon','MultiPolygon'])];b.geometry=b.buffer(0);t=b.sindex
print(len(b),b.src.value_counts().head(8).to_dict());R=[]
def ar(z):
    i=t.query(z,predicate='intersects')
    if len(i)==0:return 0,0.
    x=shapely.intersection(b.geometry.values[i],z);u=shapely.union_all(x);return int((shapely.area(x)>10).sum()),round(u.area/1e4,3)
for _,r in l.iterrows():
    q=shapely.simplify(r.geometry,1);f=shapely.Polygon if 0 else None
    fill=shapely.union_all([shapely.Polygon(p.exterior) for p in shapely.get_parts(q)])
    new=slab(OFF.get(r['name'],r.ac));ring=lambda m,s=0:fill.buffer(m+s).difference(fill.buffer(s))
    o=dict(name=r['name'],ac=round(r.ac,1),off=OFF.get(r['name']),new=new,ring30=round(ring(30).area/1e4,2),ringnew=round(ring(new).area/1e4,2))
    o['inside'],o['inside_ha']=ar(q);o['in30'],o['in30_ha']=ar(ring(30));o['innew'],o['innew_ha']=ar(ring(new))
    o['in30_rng']=[ar(ring(30,s))[1] for s in(-10,-5,5,10)];o['inside_core']=ar(q.buffer(-10));R.append(o)
json.dump(R,open('bld.json','w'));print(pd.DataFrame(R).drop(columns='off').to_string())
