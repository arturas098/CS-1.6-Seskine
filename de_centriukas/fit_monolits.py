import json,base64,io,numpy as np
from scipy import ndimage as ndi
from scipy.optimize import differential_evolution
from PIL import Image,ImageDraw
from pathlib import Path
# Original user-owned v0.3 mesh; geometry exterior only.
s=open('previous_v03.html').read();i=s.index('const data=')+len('const data=');d,j=json.JSONDecoder().raw_decode(s[i:]);
CX,CZ,F=981/36,-2072/36,67/36
names={'SK_ROOF','M_HUSH','M_BAND','M_CAP','M_GRIT','M_SOFT','M_TWIN','M_SPINE','M_SINGLE','M_WING','M_DARK','M_SMOKE','M_ECRU','M_WOOD','M_RUST'}
tri=[];colors=[];materials=[]
for m,v,idx,t,terr in d['geo']:
 if m not in names:continue
 a=np.frombuffer(base64.b64decode(v),'<f4').reshape(-1,8);ii=np.frombuffer(base64.b64decode(idx),'<u2').reshape(-1,3);p=a[ii];c=p.mean(axis=1);mask=(abs(c[:,0]-CX)<19)&(abs(c[:,2]-CZ)<21)&(c[:,1]>F-1.6);p=p[mask];
 if len(p)==0:continue
 # Material colors sampled directly from the v0.3 model texture at each triangle's UV centroid.
 tex=np.array(Image.open(io.BytesIO(base64.b64decode(t))).convert('RGB'));uv=p[:,:,6:8].mean(axis=1)%1;uvx=(uv[:,0]*tex.shape[1]).astype(int)%tex.shape[1];uvy=(uv[:,1]*tex.shape[0]).astype(int)%tex.shape[0];co=tex[uvy,uvx]
 q=p[:,:,:3].copy();q[:,:,0]-=CX;q[:,:,1]-=F;q[:,:,2]-=CZ
 tri.append(q);colors.append(co);materials.extend([m]*len(q))
tri=np.concatenate(tri);colors=np.concatenate(colors);np.savez_compressed('monolith_template.npz',tri=tri,colors=colors,materials=np.array(materials));print('template tris',len(tri),'bounds',tri.reshape(-1,3).min(axis=0),tri.reshape(-1,3).max(axis=0),flush=True)
# Project every upper facade/roof triangle onto a 0.25 m raster. Roof pattern used to orient the asymmetrical tower.
R=4;L=20;dim=2*L*R+1;im=Image.new('F',(dim,dim),0);dr=ImageDraw.Draw(im)
for order in np.argsort(tri[:,:,1].mean(axis=1)):
 p=tri[order];h=p[:,1].mean()
 if h<19:continue
 pts=[((float(q[0])+L)*R,(float(-q[2])+L)*R) for q in p];dr.polygon(pts,fill=float(h))
A=np.array(im);np.save('template_roof.npy',A)
D=np.load('extended_dsm.npz');N,T,G=D['ndsm'],D['top'],D['ground'];feats=[f for f in json.load(open('extended_30.json')) if f['id'] in [10,12,13,14,15,16,18]]
results=[]
for f in feats:
 mx,my=f['x']+125,f['y']+125;cx,cy=int(round(mx)),int(round(my));r=24;yy,xx=np.mgrid[cy-r:cy+r+1,cx-r:cx+r+1];target=N[yy,xx];truth=target>30;xy=np.stack((xx-mx,yy-my),0);upper=f['height50'];nextra=3 if upper>45 else 0
 def fun(s):
  theta,sx,sy,dx,dy=s;c=np.cos(theta);sn=np.sin(theta);X=xy[0]-dx;Y=xy[1]-dy;u=(c*X+sn*Y)/sx;v=(-sn*X+c*Y)/sy
  p=ndi.map_coordinates(A,[(v+L)*R,(u+L)*R],order=1,mode='constant',cval=0,prefilter=False);mm=p>18
  inter=np.sum(mm&truth);union=np.sum(mm|truth);valid=(mm&truth);err=np.median(np.abs((p[valid]-38.639)-(target[valid]-upper))) if valid.any() else 20
  return 1-inter/max(1,union)+.045*min(err,12)+.012*((sx-1)**2+(sy-1)**2)
 opt=differential_evolution(fun,[(-np.pi,np.pi),(.82,1.30),(.90,1.30),(-3.5,3.5),(-3.5,3.5)],seed=7,popsize=7,maxiter=30,tol=.005,polish=False)
 a,sx,sy,dx,dy=opt.x;f.update(dict(x=f['x']+float(dx),y=f['y']+float(dy),angle=float(a),sx=float(sx),sy=float(sy),fit_error=float(opt.fun),extra_floors=nextra,estimated_floors=13+nextra,upper_roof_rel=float(f['height50']),top_roof_rel=float(f['roof_z95']-f['ground_med']),edge=bool(f['x']>740 or f['y']>488),label='M'+str(len(results)+1)))
 results.append(f);print(f['id'], 'fit',np.round(opt.x,3),'score',opt.fun,'floors',f['estimated_floors'],flush=True)
json.dump(results,open('monolits.json','w'),ensure_ascii=False,indent=2)
# visual footprint alignment on 1997 historical ortho
im=Image.open('historical/1997_ortho.png').convert('RGB');dr=ImageDraw.Draw(im,'RGBA');
for f in results:
 a,sx,sy=f['angle'],f['sx'],f['sy'];c,s=np.cos(a),np.sin(a);x,y=f['x'],f['y'];
 for z in np.arange(-L,L,.5):
  for u in np.arange(-L,L,.5):
   if A[int((z+L)*R),int((u+L)*R)]<18:continue
   X=c*u*sx-s*z*sy+x;Y=s*u*sx+c*z*sy+y;dr.rectangle((X*2-1,(500-Y)*2-1,X*2+1,(500-Y)*2+1),fill=(255,110,40,120))
 dr.text((x*2,(500-y)*2),f"{f['label']} {f['estimated_floors']}a",fill='white',stroke_width=2,stroke_fill='black')
im.save('monolits_fit.jpg',quality=90)
