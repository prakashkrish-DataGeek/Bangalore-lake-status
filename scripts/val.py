import numpy as np,analyse as A,json
from PIL import Image,ImageDraw
r=np.random.default_rng(7);idx=np.load('idx.npy');pts=[]
# checked on single dates, not the composite, so the picture and the class come from the same day
for d in('2019-02-23','2026-03-13'):
    s=A.scene(d);c=A.classes(s)['base']
    fc=lambda b,h:np.stack([np.nan_to_num(np.clip(s[x]/h[i],0,1)**.7*255).astype('u1') for i,x in enumerate(b)],-1)
    rgb=fc(('B04','B03','B02'),(2200,2200,2200));nir=fc(('B08','B11','B04'),(5000,4000,2500))
    for k in(1,2,3):
        y,x=np.nonzero((idx>0)&(c==k)&(np.pad(idx,0)>0));used=[]
        for q in r.permutation(len(y)):
            L=idx[y[q],x[q]]
            if used.count(L)<1 and 20<y[q]<A.H-20 and 20<x[q]<A.W-20:used.append(L);pts.append((d,int(y[q]),int(x[q]),k,rgb[y[q]-12:y[q]+13,x[q]-12:x[q]+13],nir[y[q]-12:y[q]+13,x[q]-12:x[q]+13]))
            if len(used)==15:break
o=r.permutation(len(pts));json.dump([[pts[i][0],pts[i][1],pts[i][2],pts[i][3]] for i in o],open('valkey.json','w'))
S=100;im=Image.new('RGB',(S*2*6,(S+11)*15));d=ImageDraw.Draw(im)
for n,i in enumerate(o):
    X,Y=(n%6)*2*S,(n//6)*(S+11)
    for h in(0,1):
        im.paste(Image.fromarray(pts[i][4+h]).resize((S-2,S-2),0),(X+h*S,Y+11));p=12.5*(S-2)/25;d.rectangle([X+h*S+p-3,Y+11+p-3,X+h*S+p+3,Y+11+p+3],outline='yellow')
    d.text((X+2,Y),str(n),fill='white')
im.crop((0,0,1200,111*8)).save('v1.png');im.crop((0,111*8,1200,111*15)).save('v2.png');print(len(pts))
