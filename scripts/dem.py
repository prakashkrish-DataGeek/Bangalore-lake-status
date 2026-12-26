import heapq,numpy as np,rasterio,os,numba as nb,json,geopandas as g
from rasterio.merge import merge
from rasterio.warp import reproject,Resampling
from rasterio.transform import from_origin
from rasterio.features import rasterize
os.environ['CURL_CA_BUNDLE']=os.path.expanduser('~/.ccr/ca-bundle.crt')
u='https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N%d_00_E077_00_DEM/Copernicus_DSM_COG_10_N%d_00_E077_00_DEM.tif'
a,t=merge([rasterio.open(u%(n,n)) for n in(12,13)],bounds=(77.25,12.65,77.98,13.35))
x0,y1=745000,1477000;w=int(78000/30);h=int(78000/30);T=from_origin(x0,y1,30,30);z=np.full((h,w),np.nan,'f4')
reproject(a[0],z,src_transform=t,src_crs=4326,dst_transform=T,dst_crs=32643,resampling=Resampling.bilinear,dst_nodata=np.nan)
z[z<=0]=np.nan
@nb.njit
def flow(z):
    h,w=z.shape;import_heap=[(0.0,0,0)];import_heap.pop();done=np.zeros((h,w),np.bool_);par=np.full((h,w),-1,nb.int64);order=np.empty(h*w,nb.int64);n=0
    for i in range(h):
        for j in range(w):
            if np.isnan(z[i,j]):done[i,j]=True;continue
            e=i in(0,h-1) or j in(0,w-1)
            if not e:
                for a in(-1,0,1):
                    for b in(-1,0,1):
                        if np.isnan(z[i+a,j+b]):e=True
            if e:heapq.heappush(import_heap,(float(z[i,j]),i,j));done[i,j]=True
    while import_heap:
        q,i,j=heapq.heappop(import_heap);order[n]=i*w+j;n+=1
        for a in(-1,0,1):
            for b in(-1,0,1):
                k,l=i+a,j+b
                if 0<=k<h and 0<=l<w and not done[k,l]:
                    done[k,l]=True;par[k,l]=i*w+j;heapq.heappush(import_heap,(max(q+1e-4,float(z[k,l])),k,l))
    acc=np.ones(h*w)
    for m in range(n-1,-1,-1):
        c=order[m];p=par[c//w,c%w]
        if p>=0:acc[p]+=acc[c]
    return acc.reshape(h,w)
acc=flow(z.astype('f8'))
l=g.read_file('major.gpkg');r=rasterize([(q,i+1) for i,q in enumerate(l.geometry)],z.shape,transform=T,dtype='u1',all_touched=True)
o=[round(float(acc[r==i+1].max()*900/1e6),1) for i in range(len(l))]
el=[round(float(np.nanmedian(z[r==i+1]))) for i in range(len(l))]
json.dump(dict(catch=o,elev=el),open('dem.json','w'))
for n,a,b in zip(l.name,o,el):print(n,a,b,end=' | ')
