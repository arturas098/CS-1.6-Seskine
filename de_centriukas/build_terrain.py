#!/usr/bin/env python3
import json,glob,os,hashlib,subprocess
from pathlib import Path
import laspy,numpy as np
from scipy.interpolate import LinearNDInterpolator
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt
from PIL import Image
X0,Y0=579875,6064875
WIDTH,HEIGHT=750,500
NX,NY=WIDTH+1,HEIGHT+1
OUT=Path('output');OUT.mkdir(exist_ok=True)
idxs=[];zs=[];stats=[]
for f in sorted(glob.glob('raw/*.las')):
 a=laspy.read(f); x=np.asarray(a.x);y=np.asarray(a.y);z=np.asarray(a.z)
 ground=np.asarray(a.classification)==2
 # A broad physically plausible band, verified against the other 11 tile ground distributions.
 good=ground & np.isfinite(z) & (z>=100) & (z<=250)
 inside=good & (x>=X0-.5)&(x<X0+WIDTH+.5)&(y>=Y0-.5)&(y<Y0+HEIGHT+.5)
 c=np.rint(x[inside]-X0).astype(np.int32);r=np.rint(y[inside]-Y0).astype(np.int32)
 idxs.append(r*NX+c);zs.append(z[inside].astype(np.float32))
 stats.append(dict(tile=Path(f).stem,points=len(a.points),ground=int(ground.sum()),rejected_ground=int((ground&~good).sum()),ground_used=int(inside.sum()),sha256=hashlib.file_digest(open(f,'rb'),'sha256').hexdigest(),header_creation_date=str(a.header.creation_date)))
 print(stats[-1],flush=True)
i=np.concatenate(idxs); z=np.concatenate(zs); del idxs,zs
# sort by grid cell, then elevation; use median within each populated 1m cell
ix=np.lexsort((z,i)); i=i[ix];z=z[ix];del ix
unique,start,count=np.unique(i,return_index=True,return_counts=True)
median=(z[start+(count-1)//2]+z[start+count//2])*.5
h=np.full(NX*NY,np.nan,np.float32);h[unique]=median;h=h.reshape(NY,NX)
valid=np.isfinite(h); missing=np.argwhere(~valid); present=np.argwhere(valid)
# Delaunay interpolation only between measured cell centers. Nearest-neighbor for hull gaps.
print('known',valid.sum(),'missing',len(missing),flush=True)
interp=LinearNDInterpolator(present,h[valid]);vals=interp(missing)
if np.isnan(vals).any():
 tree=cKDTree(present);_,k=tree.query(missing[np.isnan(vals)],k=1);vals[np.isnan(vals)]=h[valid][k]
h[~valid]=vals
assert np.isfinite(h).all()
# GeoTIFF exported with 1m centers exactly on mesh nodes, north-up.
asc=OUT/'terrain_1m.asc'
with open(asc,'w') as f:
 f.write(f'ncols {NX}\nnrows {NY}\nxllcenter {X0}\nyllcenter {Y0}\ncellsize 1\nNODATA_value -9999\n'); np.savetxt(f,h[::-1],fmt='%.3f')
subprocess.run(['gdal_translate','-a_srs','EPSG:3346','-ot','Float32','-co','COMPRESS=DEFLATE','-co','PREDICTOR=3',str(asc),str(OUT/'terrain_1m.tif')],check=True);asc.unlink()
np.save(OUT/'terrain_1m.npy',h)
# Provenance mask: 255 = cell sampled, 0 = gap filled.
Image.fromarray(valid[::-1].astype(np.uint8)*255).save(OUT/'measured_mask.png')
# Browser grid uses exact 2 m node subset, PNG encodes elevation in cm offset from base.
base=int(np.floor(h.min())); mesh=h[::2,::2]; code=np.rint((mesh-base)*100).astype(np.uint16)
rgb=np.zeros((*mesh.shape,3),np.uint8);rgb[:,:,0]=code>>8;rgb[:,:,1]=code&255
Image.fromarray(rgb).save(OUT/'terrain_2m.png',optimize=True)
# OBJ local meters, Y = elevation above base, +Z = south; faces CCW facing up.
with open(OUT/'terrain_2m.obj','w') as f:
 f.write(f'# de_centriukas v0.1 LKS94 origin {X0} {Y0} elevation base {base}m; axes +X east +Y up +Z south; meters\n')
 for r in range(mesh.shape[0]):
  for c in range(mesh.shape[1]):f.write(f'v {c*2} {mesh[r,c]-base:.3f} {-r*2}\n')
 nc=mesh.shape[1]
 for r in range(mesh.shape[0]-1):
  for c in range(nc-1):
   a=r*nc+c+1;b=a+1;d=a+nc;e=d+1;f.write(f'f {a} {b} {d}\nf {b} {e} {d}\n')
dist=distance_transform_edt(~valid)
meta=dict(name='de_centriukas',version='0.1',crs='EPSG:3346 (LKS-94)',bbox=[X0,Y0,X0+WIDTH,Y0+HEIGHT],crop='approximate half-tile margins around two core tiles, rectangle confirmed using official tile geometries',width=WIDTH,height=HEIGHT,grid_spacing_m=1,grid_size=[NX,NY],viewer_spacing_m=2,viewer_size=[mesh.shape[1],mesh.shape[0]],base_elevation=base,min_elevation=round(float(h.min()),3),max_elevation=round(float(h.max()),3),ground_cells=int(valid.sum()),interpolated_cells=int((~valid).sum()),max_distance_to_measured_m=round(float(dist.max()),2),method='Class 2, physical range 100–250 m, 1 m node bin median; Delaunay linear gap fill, nearest at hull; streets and sidewalks not modelled separately.',source='Vilnius municipal ArcGIS LiDAR dashboard',tiles=stats)
json.dump(meta,open(OUT/'metadata.json','w'),ensure_ascii=False,indent=2); print(json.dumps({k:v for k,v in meta.items() if k!='tiles'},indent=2),flush=True)
