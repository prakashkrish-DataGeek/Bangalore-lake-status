"""Lake units on KSRSAC outlines: tanks matched to the named OpenStreetMap lakes, plus unmatched tanks of 25 acres or more."""
import geopandas as g,shapely
t=g.read_file('ks/tanks.gpkg');t['OBJECTID']=t.OBJECTID.astype(int);m=g.read_file('osm/major.gpkg');t=t[t.geometry.notna()&~t.geometry.is_empty];c=g.read_file('corps.gpkg').to_crs(32643);U=c.union_all()
R=[];used=set()
for _,r in m.iterrows():
    x=t[t.intersects(r.geometry)].copy();ov=x.intersection(r.geometry).area;x=x[(ov>.02*r.geometry.area)|(ov>.5*x.area)]
    assert not used&set(x.OBJECTID),(r['name'],used&set(x.OBJECTID));used|=set(x.OBJECTID)
    R.append(dict(name=r['name'],corp=r.corp,osm=round(r.ac,1),geometry=x.union_all()))
NM={721:'Kundalahalli Lake',722:'Nallurahalli Lake',725:'Hoodi Lake',768:'Unnamed tank 768',863:'Puttenahalli Lake (Yelahanka)',968:'Chikka Begur Lake',1000:'Arekere Lake',1136:'Abbigere Lake'}
for i,n in NM.items():
    q=t[t.OBJECTID==i].geometry.iloc[0];R.append(dict(name=n,corp=c[c.contains(q.representative_point())].name.iloc[0],osm=None,geometry=q))
d=g.GeoDataFrame(R,crs=32643);d.geometry=d.buffer(0);d['ac']=d.area/4046.86;d=d.sort_values('ac',ascending=False).reset_index(drop=True);d.to_file('major.gpkg');print(len(d))
