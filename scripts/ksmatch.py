import geopandas as g,pandas as pd,numpy as np,shapely
k=g.read_file('ks/ks.gpkg').to_crs(32643);k.geometry=k.buffer(0);isl=k[k.LULC_Desc_2=='Island'];t=k[k.LULC_Desc_2=='Tank'].copy()
print('islands within tanks area ha',t.union_all().intersection(isl.union_all()).area/1e4,isl.area.sum()/1e4)
t.geometry=t.difference(isl.union_all());t['ac']=t.area/4046.86;print('dup overlap ha',(t.area.sum()-t.union_all().area)/1e4)
c=g.read_file('corps.gpkg').to_crs(32643);U=c.union_all();t['cin']=t.representative_point().within(U)
i=t[t.cin];print('in corps',len(i),'ha',i.area.sum()/1e4,'>=25ac',(i.ac>=25).sum(),'>=1',(i.ac>=1).sum(),'all>=25',(t.ac>=25).sum())
m=g.read_file('major.gpkg');w=g.read_file('water.gpkg').to_crs(32643)
rows=[]
for a,r in m.iterrows():
    x=t[t.intersects(r.geometry)].copy();x['ov']=x.intersection(r.geometry).area
    x=x[(x.ov>.02*r.geometry.area)|(x.ov>.5*x.area)];u=x.union_all() if len(x) else shapely.Polygon()
    rows.append((r['name'],round(r.ac,1),len(x),[round(v,1) for v in x.ac],round(u.area/4046.86,1),round(100*u.intersection(r.geometry).area/r.geometry.area),round(100*u.intersection(r.geometry).area/max(u.area,1)),x.OBJECTID.tolist()))
print(pd.DataFrame(rows,columns=['name','osm','n','parts','ks_ac','%osm in ks','%ks in osm','ids']).to_string())
used={q for r in rows for q in r[-1]}
o=i[(i.ac>=25)&~i.OBJECTID.isin(used)];wp=w[w.geom_type.isin(['Polygon','MultiPolygon'])]
for _,r in o.iterrows():
    p=g.GeoSeries([r.geometry.representative_point()],crs=32643).to_crs(4326)[0];v=wp[wp.intersects(r.geometry)]
    print('UNMATCHED',r.OBJECTID,round(r.ac,1),round(p.y,4),round(p.x,4),[(n,round(q.intersection(r.geometry).area/4046.86,1)) for n,q in zip(v.name,v.geometry) if q.intersection(r.geometry).area>2000][:4])
t.to_file('ks/tanks.gpkg')
