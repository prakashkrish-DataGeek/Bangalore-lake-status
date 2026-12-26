"""Turn the measurements into the files the map page reads. Usage: build.py pilot|full"""
import sys,json,numpy as np,geopandas as g,pandas as pd,shapely,csv,os,collections,subprocess
from PIL import Image
from rasterio.warp import reproject,Resampling,transform_bounds
from rasterio.transform import from_bounds
import analyse as A
mode=sys.argv[1];OUT='site';os.makedirs(OUT,exist_ok=True)
l=g.read_file('major.gpkg');w=json.load(open('water.json'));late=json.load(open('latew.json'));B=json.load(open('bld.json'));D=json.load(open('dem.json'));G=json.load(open('gsw.json'));Y=sorted(w)
N=list(l.name);cx=l.representative_point().to_crs(4326).x.values;N=[(n if n!='Hosakere' else 'Hosakere (Haralur side)' if cx[i]>77.6 else 'Hosakere (Kengeri side)') for i,n in enumerate(N)]
N=[{'Ulsoor Lake':'Halasuru (Ulsoor) Lake','Sarakki Kere':'Sarakki Lake','Unnamed tank 768':'Unnamed tank, Jeevanahalli','Lal Bahadur Shastri Nagar Lake':'LBS Nagar Lake'}.get(n,n) for n in N]
DH='https://www.deccanherald.com/india/karnataka/bengaluru/'
drained=DH+'how-the-greater-bengaluru-authority-plans-to-bring-drained-lakes-back-to-life-3913368'
W={ # restoration register: name -> (note, source, excluded from ranking)
'Bellandur Lake':('Inflow diverted for desilting from about 2020. Silt removal still under way in December 2026.',DH+'bangalore-development-authority-to-complete-bellandur-lake-desilting-by-march-4261746',1),
'Varthur Lake':('Inflow diverted for desilting from about 2020; desilting since completed. Weed removal under way in December 2026.',DH+'bda-begins-desilting-remaining-7023-acres-of-bellandur-lake-de-weeding-underway-at-varthur-lake-4251229',1),
'Hebbal Lake':('Drained in February 2026 for desilting and bund work.',drained,1),'Nagawara Lake':('Drained in February 2026 for desilting and bund work.',drained,1),
'Halasuru (Ulsoor) Lake':('Drained in late February 2026 for its first desilting in 20 years.',drained,1),
'Sarakki Lake':('Rejuvenated in 2023, as reported. The water returned earlier, by 2021, in the images.',drained,0),
'Kaggadasapura Lake':('Desilting, embankments and inlets reported complete.',DH+'bbmp-completes-key-restoration-works-at-kaggadasapura-lake-3372170',0),
'Kalkere Lake':('Rs 10 crore was allotted for desilting in 2025–26. No report was found that the lake was drained.',DH+'bbmp-allocates-rs-50-cr-to-develop-24-lakes-kalkere-gets-highest-funding-3634095',0),
'Hosakerahalli Lake':('Restoration began in March 2023 and was reported halted in 2024.','https://sandrp.in/2025/03/11/2024-approach-to-restore-bengaluru-lakes/',0),
'Doddabidirakallu Kere':('Funds allotted in 2025–26 for sewage diversion, pathways and a culvert.',DH+'bbmp-allocates-rs-50-cr-to-develop-24-lakes-kalkere-gets-highest-funding-3634095',0)}
OFF={'Bellandur Lake':890,'Varthur Lake':450,'Hebbal Lake':192,'Nagawara Lake':92,'Halasuru (Ulsoor) Lake':124,'Madiwala Lake':270}
v={k:np.array([w[y]['var'][k] for y in Y],float) for k in('base','strict','loose')};S={k:a[:,:,1:]/a[:,:,1:].sum(2,keepdims=True)*100 for k,a in v.items()}
chg={k:s[-3:,:,0].mean(0)-s[:3,:,0].mean(0) for k,s in S.items()};s=S['base'];early=s[:3,:,0].mean(0)
def status(i):
    c=[chg[k][i] for k in chg];last=s[-1,i,0]
    if W.get(N[i],(0,0,0))[2]:return 'works'
    if max(c)<=-10 and last<=early[i]-10:return 'loss'
    if min(c)>=10 and last>=early[i]+10:return 'gain'
    if s[:3,i,0].mean()<10 and s[-3:,i,0].mean()<10:return 'none'
    return 'same' if max(map(abs,c))<10 else 'mixed'
st=[status(i) for i in range(len(N))]
# shortlist: percentile ranks among lakes not under restoration; 500 scenarios vary weights, class limits and outline position
R=np.array([i for i,x in enumerate(st) if x!='works']);rk=lambda x:pd.Series(x).rank(pct=True).values
ac=np.array([OFF.get(n,a) for n,a in zip(N,l.ac)]);ca=np.array(D['catch']);r=np.random.default_rng(1);hit=np.zeros(len(R))
sh=lambda b,j:(b['in30_ha'] if j==2 else b['in30_rng'][j if j<2 else j-1])/b['ring30']*100
matter=lambda a:a*rk(ac[R])+(1-a)*rk(ca[R])
m0=matter(.5);o0=(m0>np.median(m0))&np.array([st[i]=='loss' for i in R])
def lost(k,e,q):
    x=S[k][:,R,0];b=x[e].mean(0);return (x[q].mean(0)-b<=-10)&(x[-1]-b<=-10)
for _ in range(500):   # vary the weights, the class limits, and which two of the three years stand for each end
    m=matter(r.uniform(.25,.75));hit+=(m>np.median(m))&lost(r.choice(['base','strict','loose']),r.choice(3,2,replace=False),r.choice([7,8,9],2,replace=False))
hit=hit/500*100
rain=collections.Counter();
for q in csv.reader(open('rain.csv')):
    if q[2]=='PRCP':rain[q[1][:4]]+=int(q[3])/10
rp=l.representative_point().to_crs(4326);L=[]
geo=l.geometry.simplify(4).to_crs(4326)
for i,n in enumerate(N):
    k=np.where(R==i)[0];b=B[i]
    L.append(dict(id=i,name=n,corp=l.corp[i].replace('Bengaluru ','').replace(' City Corporation',''),ac=round(l.ac[i],1),off=OFF.get(n),lat=round(rp[i].y,5),lon=round(rp[i].x,5),box=[round(x,5) for x in geo[i].bounds],
     y=[[round(float(x),1) for x in s[a,i]] for a in range(len(Y))],late=[round(100*x/sum(late['2026-11-23'][i][1:]),1) for x in late['2026-11-23'][i][1:]],
     chg=round(float(chg['base'][i]),1),rng=[round(float(min(c[i] for c in chg.values())),1),round(float(max(c[i] for c in chg.values())),1)],ha=round(float(chg['base'][i]*l.ac[i]*.404686/100),1),status=st[i],
     works=W.get(n,(None,None))[:2],buf=b['new'],belt=b['ring30'],bn=b['in30'],bha=b['in30_ha'],bpct=round(sh(b,2),1),brng=[round(min(sh(b,j) for j in range(5)),1),round(max(sh(b,j) for j in range(5)),1)],bnew=b['innew_ha'],inn=b['inside_core'][0],inha=b['inside_core'][1],osm=None if pd.isna(l.osm[i]) else float(l.osm[i]),
     lostbuf=round(b['ring30']-b['ringnew'],2),catch=D['catch'][i],jrc=G[i],matter=round(float(m0[k[0]]*100)) if len(k) else None,short=bool(o0[k[0]]) if len(k) else False,stay=round(float(hit[k[0]])) if len(k) else None))
if mode=='pilot':keep={0}
else:keep=set(range(len(N)))
meta=dict(years=Y,rain={y:round(rain[str(int(y)-1)]) if rain[str(int(y)-1)]>300 else None for y in Y},median=[round(float(np.median(s[a,:,0])),1) for a in range(len(Y))],dates={y:list(w[y]['scenes']) for y in Y},mode=mode,ha=[[round(float((s[a,:,c]*l.ac.values).sum()*.404686/100)) for c in range(3)] for a in range(len(Y))])
# imagery to web mercator
import rasterio
b3857=transform_bounds(32643,3857,*A.BB);HW=(3400,3480) if mode=='full' else (1700,1740)
llb=transform_bounds(3857,4326,*b3857);meta['img']=[[llb[1],llb[0]],[llb[3],llb[2]]]
def rep(a,hw,rs):
    z=np.zeros(hw,a.dtype);reproject(a,z,src_transform=A.TR,src_crs=32643,dst_transform=from_bounds(*b3857,hw[1],hw[0]),dst_crs=3857,resampling=rs);return z
idx=np.load('idx.npy');msk=np.isin(idx,[k+1 for k in keep]);C=np.array([[0,0,0,0],[31,111,208,255],[30,138,74,255],[237,161,0,255]],'u1')
from concurrent.futures import ThreadPoolExecutor as T
def img(y):
    KEEPSAT=os.path.exists(f'{OUT}/sat_{y}.jpg')
    if not KEEPSAT:a=np.load(f'rgb_{y}.npy');q=np.stack([rep(a[...,j],HW,Resampling.bilinear) for j in range(3)],-1);Image.fromarray(q).save(f'{OUT}/sat_{y}.jpg',quality=72)
    c=rep(np.where(msk,np.load(f'cls_{y}.npy'),0).astype('u1'),(3400,3480),Resampling.nearest);im=Image.fromarray(c,'P');im.putpalette(C[:,:3].tobytes());im.save(f'{OUT}/cls_{y}.png',transparency=0)
if len(sys.argv)<3:
    with T(4) as e:list(e.map(img,Y+['late']))
F=lambda gs,ps:dict(type='FeatureCollection',features=[dict(type='Feature',properties=p,geometry=json.loads(shapely.to_geojson(shapely.set_precision(x,1e-5)))) for x,p in zip(gs,ps)])
json.dump(F([geo[i] for i in sorted(keep)],[dict(id=i) for i in sorted(keep)]),open(f'{OUT}/lakes.json','w'),separators=(',',':'))
c=g.read_file('corps.gpkg').to_crs(32643);U=c.union_all()
rd=g.read_file('roads.gpkg').to_crs(32643);rd=rd[rd.geom_type.isin(['LineString','MultiLineString'])];rd=g.clip(rd,U.buffer(300))
ml=lambda q:shapely.line_merge(shapely.union_all(q.values)).simplify(12)
rr=g.GeoSeries([ml(rd[rd['class'].isin(k)].geometry) for k in(['motorway','trunk'],['primary'])],crs=32643).to_crs(4326)
wa=g.read_file('water.gpkg');dr=wa[wa['class'].isin(['drain','stream','river','canal'])&wa.geom_type.isin(['LineString','MultiLineString'])].to_crs(32643);dr=g.clip(dr,U);drg=g.GeoSeries([ml(dr.geometry)],crs=32643).to_crs(4326)
bd=g.GeoSeries(c.geometry.simplify(25),crs=32643).to_crs(4326)
ctx=dict(roads=F(rr,[dict(k=0),dict(k=1)]),drains=F(drg,[{}]),corps=F(bd,[dict(name=n) for n in c.name]))
json.dump(ctx,open(f'{OUT}/context.json','w'),separators=(',',':'))
json.dump(dict(meta=meta,lakes=[x for x in L if x['id'] in keep]),open(f'{OUT}/data.json','w'),ensure_ascii=False,separators=(',',':'))
if mode=='full':
    pd.DataFrame([{**{k:x[k] for k in('name','corp','ac','off','status','chg','ha','bpct','bha','inn','inha','osm','buf','catch','matter','short','stay','lat','lon')},**{f'water_{y}':x['y'][a][0] for a,y in enumerate(Y)},**{f'green_{y}':x['y'][a][1] for a,y in enumerate(Y)}} for x in L]).to_csv('lakes_results.csv',index=False)
print(collections.Counter(st));print(meta['median'],meta['rain'])
for x in sorted(L,key=lambda x:(x['status'],x['chg'])):print(x['status'],x['name'],x['chg'],x['rng'],x['ha'],'late',x['late'][0],'belt%',x['bpct'],x['brng'],'M',x['matter'],x['short'],x['stay'])
