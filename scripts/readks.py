import sys,re,geopandas as g,pandas as pd,shapely
from lxml import etree
t=etree.parse(sys.argv[1],etree.XMLParser(resolve_entities=False,no_network=True,huge_tree=True));k='{http://www.opengis.net/kml/2.2}'
R=[]
for p in t.iter(k+'Placemark'):
    a={d.get('name'):(d.text or '').strip() for d in p.iter(k+'SimpleData')};a|={d.get('name'):(d.findtext(k+'value') or '').strip() for d in p.iter(k+'Data')};a['_n']=p.findtext(k+'name')
    c=lambda e:[tuple(map(float,x.split(',')[:2])) for x in e.find('.//'+k+'coordinates').text.split()]
    q=[shapely.Polygon(c(y.find(k+'outerBoundaryIs')),[c(i) for i in y.findall(k+'innerBoundaryIs')]) for y in p.iter(k+'Polygon')]
    a['geometry']=shapely.MultiPolygon(q) if q else None;R.append(a)
d=g.GeoDataFrame(R,crs=4326);d.to_file('ks/ks.gpkg')
print(len(d),d.columns.tolist(),d.geometry.isna().sum(),d.total_bounds);print(d.drop(columns='geometry').head(4).to_string())
for c in d.columns[:-1]:
    if d[c].nunique()<25:print(c,d[c].value_counts().to_dict())
