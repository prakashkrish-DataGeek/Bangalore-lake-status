# latest post-monsoon scene, JRC long-run water change, ESA WorldCover cross-check
import os,re,json,numpy as np,rasterio,urllib.request as u
from concurrent.futures import ThreadPoolExecutor as T
from rasterio.warp import reproject,Resampling
from rasterio.windows import from_bounds
os.environ.update(CURL_CA_BUNDLE=os.path.expanduser('~/.ccr/ca-bundle.crt'),GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR')
import analyse as A, scenes_l as S
BB=A.BB;H,W=A.H,A.W
def warp(url,out,bb=(77.44,12.80,77.80,13.16)):
    with rasterio.open(url) as s:
        w=from_bounds(*bb,s.transform).round_offsets().round_lengths();a=s.read(1,window=w);z=np.zeros((H,W),a.dtype)
        reproject(a,z,src_transform=s.window_transform(w),src_crs=s.crs,dst_transform=A.TR,dst_crs=32643,resampling=Resampling.nearest)
    np.save(out,z);return out
G='https://storage.googleapis.com/global-surface-water/downloads2021/%s/%s_70E_20Nv1_4_2021.tif'
J=[(G%(k,k),f'gsw_{k}.npy') for k in('occurrence','change','transitions','extent')]+[('https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N12E075_Map.tif','wc.npy')]
def f(j):
    try:return warp(*j)
    except Exception as e:return j[0],repr(e)[:200]
with T(5) as t:
    for r in t.map(f,J):print(r)
