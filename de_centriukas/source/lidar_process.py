import numpy as np,glob,struct,json
from scipy import ndimage as ndi
from scipy.interpolate import griddata
from pathlib import Path
bb=json.load(open('output/boundaries.json'))['red_bbox_lks94']
X0,Y0=np.floor(np.array(bb[:2])-5);X1,Y1=np.ceil(np.array(bb[2:])+5);w,h=int(X1-X0),int(Y1-Y0)
def grouped(bin,z,q,N):
 sort=np.lexsort((z,bin));key=bin[sort];z=z[sort]
 starts=np.r_[0,np.flatnonzero(np.diff(key))+1];ends=np.r_[starts[1:],len(key)]
 out=np.full(N,np.nan,np.float32);out[key[starts]]=z[starts+np.floor((ends-starts-1)*q).astype(int)]
 return out
xs=[];ys=[];zs=[];cls=[]
for f in glob.glob('raw/*.las'):
 head=open(f,'rb').read(227);off=struct.unpack_from('<I',head,96)[0];r,n=struct.unpack_from('<HI',head,105);a=np.memmap(f,mode='r',offset=off,dtype=np.dtype({'names':['xyz','cl'],'formats':[('<i4',(3,)),'u1'],'offsets':[0,15],'itemsize':r}),shape=(n,))
 xyz=a['xyz'];s=np.array(struct.unpack_from('<3d',head,131));o=np.array(struct.unpack_from('<3d',head,155));x=xyz[:,0]*s[0]+o[0];y=xyz[:,1]*s[1]+o[1];z=xyz[:,2]*s[2]+o[2];c=a['cl']&31
 m=(x>=X0)&(x<=X1)&(y>=Y0)&(y<=Y1)&(z>140)&(z<260)&(c!=7)
 xs.append((x[m]-X0).astype(np.float32));ys.append((y[m]-Y0).astype(np.float32));zs.append(z[m].astype(np.float32));cls.append(c[m]);print(f,int(m.sum()),flush=True)
x=np.concatenate(xs);y=np.concatenate(ys);z=np.concatenate(zs);c=np.concatenate(cls)
g=c==2;ix=np.clip(np.rint(x[g]).astype(int),0,w);iy=np.clip(np.rint(y[g]).astype(int),0,h);gr=grouped(iy*(w+1)+ix,z[g],.5,(w+1)*(h+1)).reshape(h+1,w+1)
valid=np.isfinite(gr);Y,X=np.mgrid[:h+1,:w+1];fill=griddata(np.c_[X[valid],Y[valid]],gr[valid],(X[~valid],Y[~valid]),method='linear');gr[~valid]=fill
bad=~np.isfinite(gr)
if bad.any():gr[bad]=gr[tuple(ndi.distance_transform_edt(bad,return_distances=False,return_indices=True)[:,bad])]
print('DTM good',valid.sum(), 'grid',gr.shape,'range',gr.min(),gr.max(),flush=True)
# DSM upper quantile at 0.5 m, exclude ground to find roof but preserve ground where none.
ix=np.clip(np.rint(x*2).astype(int),0,w*2);iy=np.clip(np.rint(y*2).astype(int),0,h*2)
dsm=grouped(iy*(w*2+1)+ix,z,.8,(w*2+1)*(h*2+1)).reshape(h*2+1,w*2+1)
v=np.isfinite(dsm);inds=ndi.distance_transform_edt(~v,return_distances=False,return_indices=True);dsm[~v]=dsm[tuple(inds[:,~v])]
# sample points genuine for public overview.
rng=np.random.default_rng(42);idx=rng.choice(len(x),size=min(240000,len(x)),replace=False);P=np.c_[x[idx]+X0,y[idx]+Y0,z[idx]]
np.savez_compressed('source/lidar_grid.npz',ground=gr,dsm=dsm,x0=X0,y0=Y0,point_sample=P,measured=valid)
print('points',len(x),flush=True)
