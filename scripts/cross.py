import numpy as np,geopandas as g,json
idx=np.load('idx.npy');l=g.read_file('major.gpkg');wc=np.load('wc.npy');c=np.load('cls_2021.npy')
m=(idx>0)&(c>0);w=wc[m];k=c[m]
print('WorldCover classes in lakes',dict(zip(*np.unique(w,return_counts=True))))
A=k==1;B=w==80;print('pixels',m.sum(),'agree water/not %.3f'%(A==B).mean(),'ours water %.3f wc %.3f'%(A.mean(),B.mean()),'kappa',((A==B).mean()-(A.mean()*B.mean()+(1-A.mean())*(1-B.mean())))/(1-(A.mean()*B.mean()+(1-A.mean())*(1-B.mean()))))
x=np.array([[ (k[idx[m]==i+1]==1).mean(),(w[idx[m]==i+1]==80).mean()] for i in range(len(l))]);print('lake corr',np.corrcoef(x.T)[0,1],'MAE pts',100*abs(x[:,0]-x[:,1]).mean());
for i in np.argsort(-abs(x[:,0]-x[:,1]))[:8]:print(l.name[i],x[i].round(2))
ch=np.load('gsw_change.npy');oc=np.load('gsw_occurrence.npy');tr=np.load('gsw_transitions.npy')
o=[]
for i,n in enumerate(l.name):
    q=idx==i+1;t=np.bincount(tr[q],minlength=256);T=q.sum();o.append(dict(ever=round(100*(np.where(oc[q]<=100,oc[q],0)>0).mean()),lost=round(100*(t[3]+t[6])/T),to_seasonal=round(100*t[8]/T),new=round(100*(t[2]+t[5])/T),perm=round(100*t[1]/T),ephem=round(100*(t[9]+t[10])/T)));print(n[:18],o[-1])
json.dump(o,open('gsw.json','w'))
