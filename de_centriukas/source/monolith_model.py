"""Insert the prior de_seskine exterior template, fitting OSM footprint and LiDAR heights.
No real interior, access route or rooftop collision is imported."""
import json,base64,math
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon,box,Point,LineString
from shapely.ops import unary_union
import mapbox_earcut as ear
targets={'B62305918':True,'B62292809':False,'B62292814':False}
source=json.load(open('source/monolith_exterior.json'))
localbbox=box(-W/2,-H/2,W/2,H/2)
def enc(x):return base64.b64encode(np.asarray(x).tobytes()).decode()
def dec(s,dt):return np.frombuffer(base64.b64decode(s),dt)
# Read old roof surfaces as a projected silhouette and separate stepped roof elevations.
roofdata=next(x for x in source if x['cat']=='mono_sk_roof')
pold=dec(roofdata['p'],np.float32).reshape(-1,3);iold=dec(roofdata['i'],np.uint32).reshape(-1,3)
roof_levels={}
for t0 in pold[iold]:
 q=Polygon(t0[:,[0,2]])
 if q.area>.01 and np.ptp(t0[:,1])<.08:
  roof_levels.setdefault(round(float(t0[:,1].mean()),2),[]).append(q)
roof_levels={k:unary_union(v).buffer(0) for k,v in roof_levels.items()}
outline=unary_union(list(roof_levels.values())).buffer(0)
oldcx,oldcz=27.25,-57.555557;oldbase=1.86
oldtop=max(float(dec(m0['p'],np.float32).reshape(-1,3)[:,1].max()) for m0 in source)
# clip a triangle in horizontal local coordinates against x/z map edges, interpolating UVs.
def cliptri(t,bounds):
 poly=list(t)
 for axis,limit,sign in [(0,bounds[0],1),(0,bounds[2],-1),(2,bounds[1],1),(2,bounds[3],-1)]:
  if not poly:break
  out=[]
  for a,b in zip(poly,poly[1:]+poly[:1]):
   ia=(a[axis]-limit)*sign>=-1e-8;ib=(b[axis]-limit)*sign>=-1e-8
   if ia:out.append(a)
   if ia!=ib:
    u=(limit-a[axis])/(b[axis]-a[axis]);c=a+(b-a)*u;c[axis]=limit;out.append(c)
  poly=out
 return poly
def add_mesh(name,cat,p,ii,group,uv=None):
 if len(ii)==0:return
 m0={'name':name,'cat':cat,'group':group,'color':COL[cat],'p':enc(np.array(p,np.float32).reshape(-1,3)),'i':enc(np.array(ii,np.uint32).ravel())}
 if uv is not None:m0['uv']=enc(np.array(uv,np.float32).reshape(-1,2))
 meshes.append(m0)
def shape_coords(q):
 return [[list(map(lambda x:round(float(x),3),k)) for k in r.coords[:-1]] for r in [q.exterior,*q.interiors]]
def local_surf(name,cat,shape,h,group):
 v=[];ids=[]
 for q in polys(shape):
  if q.area<.01:continue
  rings=[list(q.exterior.coords[:-1])]+[list(r.coords[:-1]) for r in q.interiors];pts=np.array([p for r in rings for p in r],dtype='float64');ix=ear.triangulate_float64(pts,np.cumsum([len(r) for r in rings],dtype=np.uint32));o=len(v)
  v.extend([(x,h,z) for x,z in pts]);ids.extend((ix+o).tolist())
 add_mesh(name,cat,v,ids,group)
def local_walls(name,cat,shape,lo,hi,group):
 v=[];ids=[]
 for q in polys(shape):
  for r in [q.exterior,*q.interiors]:
   for a,b in zip(r.coords[:-1],r.coords[1:]):
    if np.linalg.norm(np.array(a)-b)<1e-6:continue
    o=len(v);v.extend([(a[0],lo,a[1]),(b[0],lo,b[1]),(b[0],hi,b[1]),(a[0],hi,a[1])]);ids.extend([o,o+1,o+2,o,o+2,o+3])
 add_mesh(name,cat,v,ids,group)
for src in source:
 cat=src['cat'];COL[cat]=src['color'];textures[cat]=src['tex'];texture_specs[cat]=[1,1,'copied UV']
 Path('output/textures',cat+'.jpg').write_bytes(base64.b64decode(src['tex']))
COL['mono_section']='#898983';COL['mono_foundation']='#656258'
meshes[:]=[m0 for m0 in meshes if m0['group'] not in targets]
mono_details=[]
from shapely.affinity import affine_transform
for uid,full in targets.items():
 rec=next(r for r in records if r['id']==uid)
 w=ways[rec['osm_id']];a=np.array(w['xy']);a[:,0]-=cx;a[:,1]=cy-a[:,1]
 a=a[:-1];u=(a[1]-a[0]);u=u/np.linalg.norm(u);v=np.array([-u[1],u[0]])
 if np.dot(a[2]-a[1],v)<0:v=-v
 A=a@u;B0=a@v;su=(A.max()-A.min())/22;sv=(B0.max()-B0.min())/28
 c=(A.max()+A.min())/2*u+(B0.max()+B0.min())/2*v;mat=np.column_stack([u*su,v*sv]);offset=c-mat@np.array([oldcx,oldcz])
 fit=lambda q:affine_transform(q,[mat[0,0],mat[0,1],mat[1,0],mat[1,1],offset[0],offset[1]])
 base=rec['ground_abs_m']-BASE;top=rec['roof_abs_m']-BASE;scale=(top-base)/(oldtop-oldbase)
 H0=lambda y:base+(y-oldbase)*scale
 shape=fit(outline);visible_shape=shape if full else shape.intersection(localbbox)
 for src in source:
  pos=dec(src['p'],np.float32).reshape(-1,3).astype(float);uv=dec(src['uv'],np.float32).reshape(-1,2)
  pos[:,[0,2]]=pos[:,[0,2]]@mat.T+offset;pos[:,1]=np.maximum(base-.18,H0(pos[:,1]))
  i0=dec(src['i'],np.uint32).reshape(-1,3)
  if full:
   add_mesh(uid+' '+src['cat'],src['cat'],pos,i0,uid,uv)
  else:
   out=[];idx=[];combined=np.column_stack([pos,uv])
   for tri in combined[i0]:
    poly=cliptri(tri,localbbox.bounds)
    if len(poly)<3:continue
    o=len(out);out.extend(poly)
    for k in range(1,len(poly)-1):idx.extend([o,o+k,o+k+1])
   if out:
    out=np.array(out);add_mesh(uid+' '+src['cat'],src['cat'],out[:,:3],idx,uid,out[:,3:])
 # Close facade backing and cut faces using projected original stepped roof.
 covered=Polygon()
 for y,poly0 in sorted(roof_levels.items(),reverse=True):
  q=fit(poly0);q=q.difference(covered);covered=covered.union(fit(poly0))
  # Recess backing under the original facade; cut surfaces remain exactly on red edge.
  q=q.buffer(-.035)
  if not full:q=q.intersection(localbbox)
  if q.is_empty:continue
  top0=H0(y)-.025
  local_walls(uid+' solid section','mono_section',q,base-.17,top0,uid)
  local_surf(uid+' roof backing','mono_section',q,top0,uid)
  local_surf(uid+' bottom','mono_section',q,base-.17,uid)
 if full:
  outside=shape.buffer(1.0,join_style=2).difference(localbbox)
  local_surf(uid+' display foundation','mono_foundation',outside,base-.19,uid)
  local_walls(uid+' display foundation sides','mono_foundation',outside,-1,base-.19,uid)
 rec['geometry']=[shape_coords(q) for q in polys(visible_shape)]
 rec['center']=list(map(float,visible_shape.centroid.coords[0]))
 rec['area_m2']=round(visible_shape.area,2)
 rec['roof_patches']=[]
 rec['facade']='Imported exterior template: original de_seskine V03; fitted to approximate footprint and LiDAR height'
 rec['monolith']={'source':'de_seskine V03 exterior mesh','full_overview':full,'cut_to_red_boundary':not full,'read_only':True}
 mono_details.append({'id':uid,'full':full,'center':rec['center'],'height_m':rec['height_m'],'roof_y':top,'base_y':base})
detail_meta['monoliths']=mono_details
detail_meta['monolith_gallery']={'id':'B62305918','mode':'read-only architectural lift visualization; no player access or rooftop gameplay'}
