import os,json,math,base64,collections
import numpy as np
from shapely import make_valid,contains_xy
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union,polygonize
from scipy import ndimage as ndi
import mapbox_earcut as ear
from PIL import Image
D=json.load(open('output/boundaries.json'));bb=D['red_bbox_lks94'];B=box(*bb);cx=(bb[0]+bb[2])/2;cy=(bb[1]+bb[3])/2;BASE=156;W=bb[2]-bb[0];H=bb[3]-bb[1]
P=make_valid(Polygon(D['playable_polygon_lks94'])).intersection(B)
Z=np.load('source/lidar_grid.npz');g=Z['ground'];dsm=Z['dsm'];x0,y0=float(Z['x0']),float(Z['y0'])
def sample(a,x,y,step=1):
 return ndi.map_coordinates(a,np.array([(np.asarray(y)-y0)/step,(np.asarray(x)-x0)/step]),order=1,mode='nearest')
def height(x,y):return float(sample(g,[x],[y])[0])-BASE
def local(p):return [round(p[0]-cx,3),round(cy-p[1],3)]
def coords(p):return [ [local(q) for q in p.exterior.coords[:-1]], *[[local(q) for q in r.coords[:-1]] for r in p.interiors]]
def polys(p):return [] if p.is_empty else [p] if p.geom_type=='Polygon' else [q for x in getattr(p,'geoms',[]) for q in polys(x)] if not p.is_empty else []
def arcgeom(f):
 p=Polygon()
 for r in f.get('geometry',{}).get('rings',[]):p=p.symmetric_difference(make_valid(Polygon(r)))
 return p
osm=json.load(open('source/osm_lks.json'));ways={w['id']:w for w in osm['ways']}
def addr(t):return (t.get('addr:street','')+' '+t.get('addr:housenumber','')).strip()
admin=[(arcgeom(f),f['attributes']) for f in json.load(open('source/city_admin.json'))['features']]
addresspoints=[(Point(n['xy']),addr(n['tags'])) for n in osm['nodes'] if addr(n['tags'])]
osm_b=[]
for w in osm['ways']:
 t=w['tags'];xy=w['xy']
 if len(xy)>3 and xy[0]==xy[-1] and t.get('building') and t['building']!='no':
  p=make_valid(Polygon(xy))
  if p.intersection(B).area>1:osm_b.append((p,t,w['id'],'OSM'))
for r in osm['relations']:
 t=r['tags']
 if t.get('building'):
  outer=[];inner=[]
  for m in r['members']:
   if m['type']=='way' and m['ref'] in ways:
    xy=ways[m['ref']]['xy']
    if len(xy)>1:(inner if m.get('role')=='inner' else outer).append(LineString(xy))
  if outer:
   p=unary_union(list(polygonize(outer))).difference(unary_union(list(polygonize(inner))))
   if p.intersection(B).area>1:osm_b.append((p,t,r['id'],'OSM relation'))
# Prefer official footprints where genuinely equivalent; OSM has address + newer objects and multi-level outline.
official=[(arcgeom(f),f['attributes']) for f in json.load(open('source/grpk_buildings.json'))['features']]
builds=[]
for p,t,id,src in osm_b:
 for q,at in official:
  i=p.intersection(q).area
  if i>0 and i/p.area>.80 and i/q.area>.80:
   p=q;src='GRPK + OSM';break
 builds.append((p,t,id,src))
covered=unary_union([p for p,*_ in builds])
for q,at in official:
 if q.intersection(B).area>3 and q.intersection(covered).area<q.area*.35:
  gap=q.difference(covered.buffer(.15))
  if gap.area>4:builds.append((gap,{},str(at['OBJECTID']),'GRPK'))
# arrays per object; triangles indexed with material index in each mesh.
meshes=[]
COL={'ground':'#726c55','side':'#625c4e','road':'#545652','parking':'#5d605c','wall':'#ded8c9','roof':'#969590','roofpart':'#b8b8b0','bridge':'#999e9c','rail':'#d7d4ca','tunnel':'#777872','tunnelWall':'#a16142','tunnelCeil':'#b7b7ad','portalConcrete':'#b5b1a7','portalCap':'#c3c0b7','stairs':'#777a74','stairRiser':'#77746e'}
def mesh(name,cat,verts,inds,group=None):
 if not inds:return
 meshes.append({'name':name,'cat':cat,'group':group,'color':COL[cat],'p':base64.b64encode(np.array(verts,np.float32).tobytes()).decode(),'i':base64.b64encode(np.array(inds,np.uint32).tobytes()).decode()})
def triangulate(p):
 rings=[list(p.exterior.coords[:-1])]+[list(r.coords[:-1]) for r in p.interiors];pts=np.array([v for r in rings for v in r],dtype='float64');idx=ear.triangulate_float64(pts,np.cumsum([len(r) for r in rings],dtype=np.uint32));return pts,idx.tolist()
def surf(name,cat,geom,fn,group=None):
 vs=[];inds=[]
 for p in polys(geom):
  if p.area<.01:continue
  pts,idx=triangulate(p);off=len(vs)//3
  for x,y in pts:vs.extend([x-cx,fn(x,y),cy-y])
  # earcut with world x/y results orientation Y upward since z=-y
  inds.extend([off+i for i in idx])
 mesh(name,cat,vs,inds,group)
def walls(name,cat,geom,lo,hi,group=None,omit=None):
 vs=[];ix=[]
 for p in polys(geom):
  for r in [p.exterior,*p.interiors]:
   for a,b in zip(r.coords[:-1],r.coords[1:]):
    if omit and omit(a,b):continue
    o=len(vs)//3
    for (x,y),fn in [(a,lo),(b,lo),(b,hi),(a,hi)]:vs.extend([x-cx,fn(x,y),cy-y])
    ix.extend([o,o+1,o+2,o,o+2,o+3])
 mesh(name,cat,vs,ix,group)
def flat(z):return lambda x,y:z
def prism(name,shape,lo,hi,group=None,cat='wall',roof='roof'):
 walls(name+' walls',cat,shape,lo,hi,group);surf(name+' roof',roof,shape,hi,group);surf(name+' bottom',cat,shape,lo,group)
def path(w):return LineString(ways[str(w)]['xy'])
tunnel=path(108318992); stair_ids=[108318993,945742625,340993388];stairs=[path(i) for i in stair_ids]; stair_w=4.2
tun_shape=tunnel.buffer(2.15,cap_style=2).intersection(B)
stair_shapes=[s.buffer(stair_w/2,cap_style=2).intersection(B) for s in stairs]
lower_ends=[]
for stair in stairs:
 a,b=stair.coords[0],stair.coords[-1]
 lower_ends.append(a if tunnel.distance(Point(a))<tunnel.distance(Point(b)) else b)
landings=unary_union([Point(p).buffer(2.48,quad_segs=8) for p in lower_ends]).intersection(B)
holes=unary_union([*stair_shapes,landings])
# Broad central square staircase replaces the terrain rise between 28 and 26.
def opx(x,y):return np.array([cx+(x/1226-.5)*W,cy-(y/838-.5)*H])
pla_lo=opx(501,271);pla_hi=opx(480,250);pla_line=LineString([pla_lo,pla_hi]);pla_width=10.6
pla_shape=pla_line.buffer(pla_width/2,cap_style=2).intersection(B)
holes=unary_union([holes,pla_shape])
# Terrain 1.8m lattice, exact red crop; open all three stairs, clipped exactly.
Nx=math.ceil(W/2);Ny=math.ceil(H/2);xs=np.linspace(bb[0],bb[2],Nx+1);ys=np.linspace(bb[1],bb[3],Ny+1);X,Y=np.meshgrid(xs,ys);hs=sample(g,X.ravel(),Y.ravel()).reshape(X.shape)-BASE
# Bridge DTM may include deck returns: use interpolation from road grade outside deck.
bridge_osm=path(5783948)
# GRPK level-1 ends extend to the real road joins. Keep OSM direction, cover approach joints.
ap,bp0=np.array(bridge_osm.coords[0]),np.array(bridge_osm.coords[-1]);uv=(bp0-ap)/np.linalg.norm(bp0-ap)
bridge_pts=[np.array(p) for f in json.load(open('source/grpk_road7.json'))['features'] for path0 in f['geometry']['paths'] for p in path0]
projs=[float(np.dot(p-ap,uv)) for p in bridge_pts]
bridge=LineString([ap+uv*(min(projs)-.8),ap+uv*(max(projs)+.8)])
deck=bridge.buffer(11.9,cap_style=2).intersection(B)
bridgepoints=np.array(bridge.coords);tt=np.linspace(0,1,25);bp=bridgepoints[0]+tt[:,None]*(bridgepoints[-1]-bridgepoints[0]);bh=sample(dsm,bp[:,0],bp[:,1],.5)-BASE
deckA=float(np.median(bh[:5]));deckB=float(np.median(bh[-5:]))
def deckh(x,y):
 t=np.clip(bridge.project(Point(x,y))/bridge.length,0,1);return deckA*(1-t)+deckB*t
print('Bridge top ABS',deckA+BASE,deckB+BASE,'ground samples',float(np.min(hs)+BASE),flush=True)
# Bridge underlying ground: use nearest off-deck ground values along each longitudinal road cross section.
# Only lower terrain under the actual clear span; preserve the approach embankments.
inner=LineString([bridge.interpolate(7),bridge.interpolate(bridge.length-7)]).buffer(11.9,cap_style=2).intersection(B)
mask=contains_xy(inner,X,Y); 
if mask.any():
 ii=ndi.distance_transform_edt(mask,return_distances=False,return_indices=True);nh=hs[tuple(ii[:,mask])];dh=np.array([deckh(x,y) for x,y in zip(X[mask],Y[mask])]);hs[mask]=np.minimum(hs[mask],np.minimum(nh,dh-4.9))
# Surface scans at the open stair shafts contain lower-ground returns. Fill only the
# presentation mesh around those already-modelled shafts, preserving the original LiDAR data.
well=unary_union([*stair_shapes,landings])
sink=contains_xy(well.buffer(2.65),X,Y)
if sink.any():
 weight=(~sink).astype(float);blur=lambda a:ndi.gaussian_filter(a,2.4,mode='nearest')
 expected=blur(hs*weight)/np.maximum(blur(weight),.001)
 blend=np.clip(ndi.distance_transform_edt(sink)/1.8,0,1)
 hs=np.where(sink,np.maximum(hs,hs+blend*np.maximum(expected-hs-.10,0)),hs)
# Match the covered passage's existing ceiling to the surface skin instead of allowing
# low scan returns at the portals to protrude through the interior mesh.
top_samples=[]
for st in stairs:
 a,b=st.coords[0],st.coords[-1];a=b if tunnel.distance(Point(a))<tunnel.distance(Point(b)) else a
 top_samples.append(float(ndi.map_coordinates(hs,np.array([[(a[1]-bb[1])/H*Ny],[(a[0]-bb[0])/W*Nx]]),order=1,mode='nearest')[0]))
cover_min=min(top_samples)+.15
covered=contains_xy(tun_shape.buffer(1.7).difference(well.buffer(.08)),X,Y)
hs[covered]=np.maximum(hs[covered],cover_min)
# Use adjusted terrain for all surface elevation queries.
def height(x,y):
 return float(ndi.map_coordinates(hs,np.array([[(y-bb[1])/H*Ny],[(x-bb[0])/W*Nx]]),order=1,mode='nearest')[0])
# Shape the risers' shoulders from the same landing elevations used for walking.
# The scans contain upper returns on the lower landing and depressions at entrances.
def condition_plaza_surface():
    u=(pla_hi-pla_lo)/pla_line.length
    offset=(X-pla_lo[0])*u[0]+(Y-pla_lo[1])*u[1]
    across=abs((Y-pla_lo[1])*u[0]-(X-pla_lo[0])*u[1])
    raw_bottom,raw_top=height(*pla_lo),height(*pla_hi)
    grade=raw_bottom+(raw_top-raw_bottom)*np.clip(offset/pla_line.length,0,1)
    w=np.clip((12.0-across)/5.5,0,1)*np.clip((offset+11)/6,0,1)*np.clip((pla_line.length+7-offset)/4,0,1)
    hs[:]=hs*(1-w)+grade*w
    # A gentle ramp between the parking apron and door sill replaces local outliers.
    xp=(X-cx)/W*1226+613;yp=(cy-Y)/H*838+419
    for px0,px1,py0,py1,target in [
      (724,792,432,536,12.25-.004*(yp-480)),
      (574,627,570,655,12.63-.017*(yp-590)),
      (505,650,292,443,13.13-.001*(yp-377))]:
        weight=np.clip(np.minimum.reduce([xp-px0,px1-xp,yp-py0,py1-yp])/17,0,1)
        hs[:]=hs*(1-weight)+target*weight
condition_plaza_surface()
# Ground mesh shared grid and special hole intersections.
v=np.stack([X-cx,hs,cy-Y],axis=-1).ravel().tolist();ix=[];extra=[];eidx=[]
for j in range(Ny):
 for i in range(Nx):
  cell=box(xs[i],ys[j],xs[i+1],ys[j+1]); a=j*(Nx+1)+i;b=a+1;c=a+Nx+1;dd=c+1
  if not cell.intersects(holes):ix += [a,b,c,b,dd,c]
  else:
   for q in polys(cell.difference(holes)):
    pts,idx=triangulate(q);off=len(extra)//3
    for x,y in pts:extra.extend([x-cx,height(x,y),cy-y])
    eidx.extend([off+k for k in idx])
mesh('DTM 2 m','ground',v,ix);mesh('DTM staircase cuts','ground',extra,eidx)
walls('Cropped terrain sides','side',B,flat(-1),height)
# Roads exact GRPK lines and widths, supplemented with OSM service roads and parking.
roads=[];roadprops=[]
for f in json.load(open('source/grpk_roads.json'))['features']:
 a=f['attributes'];width=float(a.get('JPLOTIS') or a.get('PLOTIS') or 4)
 if a.get('LYGMUO')==1 or a.get('TIPAS')==13:continue
 for pp in f['geometry']['paths']:
  l=LineString(pp);q=l.buffer(width/2,cap_style=2,join_style=2).intersection(B)
  if q.area>0:roads.append(q);roadprops.append({'name':a.get('VARDAS') or 'Vidinė gatvė','width_m':width,'geometry':[coords(p) for p in polys(q)],'source':'GRPK'})
for w in osm['ways']:
 t=w['tags'];xy=w['xy']
 if len(xy)>1 and t.get('highway') in ('service','residential','living_street','unclassified') and not t.get('bridge') and not t.get('tunnel'):
  l=LineString(xy);wd=4.5 if t.get('service')=='parking_aisle' else 5.2
  q=l.buffer(wd/2,cap_style=2).intersection(B); 
  if q.area>0:roads.append(q)
road_union=unary_union(roads).difference(holes)
# Drape road triangles at terrain grid scale, avoiding long triangles bridging terrain.
def drape(name,cat,q,offset):
 vs=[];idx=[];ff=lambda x,y:height(x,y)+offset
 if q.is_empty:return
 minx,miny,maxx,maxy=q.bounds
 i0=max(0,int(np.searchsorted(xs,minx,side='right')-1));i1=min(Nx,int(np.searchsorted(xs,maxx,side='left')+1))
 j0=max(0,int(np.searchsorted(ys,miny,side='right')-1));j1=min(Ny,int(np.searchsorted(ys,maxy,side='left')+1))
 for i in range(i0,i1):
  x=xs[i];X1=xs[i+1]
  for j in range(j0,j1):
   y=ys[j];Y1=ys[j+1]
   cell=box(x,y,X1,Y1)
   if not q.intersects(cell):continue
   for tri,htri in [(Polygon([(x,y),(X1,y),(x,Y1)]),(hs[j,i],hs[j,i+1],hs[j+1,i])),(Polygon([(X1,Y1),(x,Y1),(X1,y)]),(hs[j+1,i+1],hs[j+1,i],hs[j,i+1]))]:
    cp=q.intersection(tri)
    if cp.is_empty:continue
    for p0 in polys(cp):
     if p0.area<.004:continue
     pts,ii=triangulate(p0);off=len(vs)//3
     for xx,yy in pts:
      if tri.exterior.coords[0]==(x,y):u=(xx-x)/(X1-x);vv=(yy-y)/(Y1-y)
      else:u=(X1-xx)/(X1-x);vv=(Y1-yy)/(Y1-y)
      hz=htri[0]+u*(htri[1]-htri[0])+vv*(htri[2]-htri[0])+offset
      vs.extend([xx-cx,hz,cy-yy])
     idx.extend([off+k for k in ii])
 mesh(name,cat,vs,idx)
parking=[]
for w in osm['ways']:
 t=w['tags'];xy=w['xy']
 if len(xy)>3 and xy[0]==xy[-1] and t.get('amenity')=='parking' and t.get('parking')!='underground':
  q=make_valid(Polygon(xy)).intersection(B).difference(holes)
  if q.area>2:parking.append(q)
parking_union=unary_union(parking)
road_union=road_union.difference(parking_union)
drape('Street network','road',road_union,.085)
if parking:drape('Parking surfaces','parking',parking_union,.075)
# Bridge separate elevated deck and rails. Approach elevation uses DTM / deck at the edge.
prism('Šeškinės viadukas',deck,lambda x,y:deckh(x,y)-.65,deckh,'bridge','bridge','road')
a,b=bridge.coords[0],bridge.coords[-1];unit=np.array(b)-np.array(a);unit/=np.linalg.norm(unit);n=np.array([-unit[1],unit[0]])
for sign in [-1,1]:
 l=LineString([np.array(a)+n*11.4*sign,np.array(b)+n*11.4*sign]);rail=l.buffer(.17,cap_style=2).intersection(B)
 prism('Viaduko atitvaras',rail,deckh,lambda x,y:deckh(x,y)+1.05,'bridge','rail','rail')
# Underpass floor 3.2m below entrance elevations, inferred; floor/stair network exact OSM alignment.
ends=np.array([s.coords[0] for s in stairs]+[s.coords[-1] for s in stairs]); 
junctions=list(tunnel.coords)
stdefs=[];entry_heights=[]
for s,sh in zip(stairs,stair_shapes):
 a,b=s.coords[0],s.coords[-1]; 
 if tunnel.distance(Point(a))<tunnel.distance(Point(b)):a,b=b,a
 entry_heights.append(height(*a));stdefs.append((a,b,sh))
floor=float(min(entry_heights)-3.15);ceil=floor+3.05
print('stairs',entry_heights,'floor ABS',floor+BASE,flush=True)
# A continuous lined shell of the already modelled corridor and its open stair wells.
tunall=unary_union([tun_shape,*stair_shapes,landings]).buffer(.015).intersection(B)
stands=unary_union(stair_shapes)
landing_floor=landings.difference(unary_union([tun_shape,stands]))
surf('Perėjos aikštelės','tunnel',landing_floor,flat(floor),'tunnel')
surf('Požeminės perėjos grindys','tunnel',tun_shape.difference(stands),flat(floor),'tunnel')
# Solid roof slab, with matching wall faces; no exposed floating ceiling sheet.
prism('Perėjos lubų plokštė',tun_shape.buffer(.20,cap_style=2).intersection(B),flat(ceil),flat(ceil+.24),'tunnel','tunnelCeil','portalConcrete')
stairdata=[];mouths=[]
for i,(a,b,sh) in enumerate(stdefs):
 line=LineString([a,b]);length=line.length;top=height(*a)
 nsteps=31 if i<2 else 18;uv=(np.array(b)-np.array(a))/length;nn=np.array([-uv[1],uv[0]])
 mouths.append(LineString([np.array(a)+nn*2.18,np.array(a)-nn*2.18]).buffer(.27,cap_style=2))
 for step in range(nsteps):
  p=np.array(a)+uv*length*step/nsteps;q=np.array(a)+uv*length*(step+1)/nsteps
  shape=Polygon([p+nn*2.1,q+nn*2.1,q-nn*2.1,p-nn*2.1]).intersection(B);z=top+(floor-top)*(step+1)/nsteps
  surf('Laiptų pakopa','stairs',shape,flat(z),'tunnel')
  # Riser at each descending edge, joined to the tread (no double-sided gaps).
  wall=LineString([p+nn*2.1,p-nn*2.1]).buffer(.017,cap_style=2).intersection(B)
  prism('Laiptų pakopos briauna',wall,flat(z),flat(z+(top-floor)/nsteps),'tunnel','stairRiser','stairs')
 stairdata.append({'a':local(a),'b':local(b),'top':round(top,3),'floor':round(floor,3),'nsteps':nsteps,'poly':[coords(p) for p in polys(sh)]})
def well_floor(x,y):
 p=Point(x,y)
 if landings.buffer(.025).contains(p):return floor-.02
 s=min(stdefs,key=lambda s:LineString([s[0],s[1]]).distance(p))
 line=LineString([s[0],s[1]])
 return height(*s[0])+(floor-height(*s[0]))*np.clip(line.project(p)/line.length,0,1)-.14
# Outer ring follows the UNION, not three independently overlapping strips.
# At the ends, omit only the existing stair mouths. The ring is outside the walking surface.
ring0=tunall.buffer(.25,join_style=2).difference(tunall).difference(unary_union(mouths)).intersection(B)
covered_ring=ring0.intersection(tun_shape.buffer(.28,cap_style=2)).difference(well.buffer(.06))
open_ring=ring0.difference(covered_ring)
prism('Vientisos vidinės perėjos sienos',covered_ring,flat(floor-.045),flat(ceil+.01),'tunnel','tunnelWall','portalConcrete')
def coping(x,y):return max(height(x,y)+.72,well_floor(x,y)+1.03)
def seam(x,y):return max(well_floor(x,y)+.14,coping(x,y)-.86)
prism('Vientisos laiptų ir aikštelių atraminės sienos',open_ring,well_floor,seam,'tunnel','tunnelWall','portalConcrete')
prism('Vientisas laiptų parapetas',open_ring,seam,lambda x,y:coping(x,y)-.105,'tunnel','portalConcrete','portalConcrete')
cap=open_ring.buffer(.036,join_style=2).difference(tunall.buffer(-.015)).difference(unary_union(mouths)).intersection(B)
prism('Vientisa parapeto kepurė',cap,lambda x,y:coping(x,y)-.105,coping,'tunnel','portalCap','portalCap')
# Full-width central staircase, inferred from terrain change and orthophoto.
pla_top=height(*pla_hi);pla_bottom=height(*pla_lo);pla_rise=pla_top-pla_bottom
pu=(pla_hi-pla_lo)/pla_line.length;pn=np.array([-pu[1],pu[0]])
# Put risers across the entire modelled passage rather than leaving a sloping terrain mound.
npla=max(2,int(round(abs(pla_rise)/.17)))
for i in range(npla):
 a=pla_lo+pu*pla_line.length*i/npla;b=pla_lo+pu*pla_line.length*(i+1)/npla
 y=pla_bottom+pla_rise*(i+1)/npla
 shape=Polygon([a+pn*pla_width/2,b+pn*pla_width/2,b-pn*pla_width/2,a-pn*pla_width/2]).intersection(B)
 surf('Aikštės platūs laiptai','stairs',shape,flat(y),'plazaSteps')
 if i>=0:
  vs=[*local(a+pn*pla_width/2),*local(a-pn*pla_width/2)]
  prism('Aikštės pakopos briauna',LineString([a+pn*pla_width/2,a-pn*pla_width/2]).buffer(.015,cap_style=2),flat(min(y,y-pla_rise/npla)),flat(max(y,y-pla_rise/npla)),'plazaSteps','stairs','stairs')
plaza_steps={'a':local(pla_lo),'b':local(pla_hi),'bottom':pla_bottom,'top':pla_top,'width_m':pla_width,'nsteps':npla,'geometry':[coords(q) for q in polys(pla_shape)],'status':'approximate orthophoto and LiDAR stair geometry'}
# Roof height extraction: surface cells within eroded footprint; robust percentile and coherent elevated patches.
records=[];collisions=[]
def roof_cells(p):
 q=p.buffer(-.85)
 if q.is_empty:q=p.buffer(-.2)
 if q.is_empty:q=p
 x,y,Xx,Yy=q.bounds;i0=max(0,math.floor((x-x0)*2));j0=max(0,math.floor((y-y0)*2));i1=min(dsm.shape[1],math.ceil((Xx-x0)*2)+1);j1=min(dsm.shape[0],math.ceil((Yy-y0)*2)+1)
 if i1<=i0 or j1<=j0:return None
 X,Y=np.meshgrid(x0+np.arange(i0,i1)*.5,y0+np.arange(j0,j1)*.5);z=dsm[j0:j1,i0:i1]-BASE;inside=contains_xy(q,X,Y)
 return X,Y,z,inside
for p,t,id,src in builds:
 cut=p.intersection(B)
 if cut.area<1:continue
 for pi,shape in enumerate(polys(cut)):
  if shape.area<1:continue
  address=addr(t);match=max(admin,key=lambda item:item[0].intersection(p).area,default=(Polygon(),{}));over=match[0].intersection(p).area
  if over>p.area*.4:address=match[1].get('adresas') or address
  if not address:
   aa=[a for point,a in addresspoints if p.buffer(1).contains(point)]
   if aa:address=collections.Counter(aa).most_common(1)[0][0]
  r=p.intersection(box(x0,y0,x0+(dsm.shape[1]-1)*.5,y0+(dsm.shape[0]-1)*.5))
  rp=shape.representative_point();base=height(rp.x,rp.y);cells=roof_cells(r)
  h0=base+3;quality='low';patches=[]
  if cells:
   X,Y,z,inside=cells;vals=z[inside];valid=vals[np.isfinite(vals)&(vals>base+1.1)]
   if len(valid)>6:
    h0=float(np.quantile(valid,.25));quality='LiDAR' if len(valid)>=30 else 'low'
    # Flat clusters above base. Erode then recover to reject isolated tall vegetation.
    m=inside&(z>h0+1.25);m=ndi.binary_opening(m,structure=np.ones((2,2)));lab,n=ndi.label(m)
    for k in range(1,n+1):
     mk=lab==k
     if mk.sum()<12:continue
     zz=z[mk];top=float(np.median(zz));spread=float(np.quantile(zz,.85)-np.quantile(zz,.15))
     if top<h0+1.15 or spread>3.5:continue
     points=np.column_stack([X[mk],Y[mk]])
     patch=unary_union([box(x-.25,y-.25,x+.25,y+.25) for x,y in points]).simplify(.35,preserve_topology=True).intersection(shape)
     if patch.area<2.8 or patch.area>shape.area*.86:continue
     patches.append((patch,top))
  if h0<base+1.8:h0=base+2.5;quality='low'
  uid='B'+id+('_'+str(pi+1) if pi else '')
  
  # Separate contiguous roofs with several altitudes. The generic single-height
  # cluster rejects the upper floors of both buildings due to their spread.
  if uid in ('B108352965','B15875866') and cells:
   split_ranges=([(184.7,189.5),(189.5,196)] if uid=='B108352965' else [(175,179),(179,182),(182,185),(185,189)])
   patches=[]
   for low,high in split_ranges:
    region=inside&(z+BASE>=low)&(z+BASE<high)
    lab,n=ndi.label(ndi.binary_opening(ndi.binary_closing(region,iterations=2),iterations=2))
    for k in range(1,n+1):
     valid1=(lab==k)&region
     if np.count_nonzero(valid1)<68:continue
     top=float(np.median(z[valid1]))
     pts1=np.column_stack([X[lab==k],Y[lab==k]])
     patch=unary_union([box(x-.25,y-.25,x+.25,y+.25) for x,y in pts1]).simplify(.68).buffer(.79,join_style=2).intersection(shape)
     if not patch.is_empty:patches.append((patch,top))
   # Assign overlaps to the higher tier to avoid doubled faces.
   seen=Polygon();new_parts=[]
   for piece,top in sorted(patches,key=lambda v:v[1],reverse=True):
    piece=make_valid(piece.difference(seen)).simplify(.28).intersection(shape)
    if piece.area>12:new_parts.append((piece,top));seen=unary_union([seen,piece])
   patches=new_parts
  if uid!='B667418893':prism(uid,shape,lambda x,y:min(height(x,y)-.3,h0-.3),flat(h0),uid)
  roofout=[]
  for k,(patch,top) in enumerate(patches if uid!='B667418893' else []):
   prism(uid+'_roof_'+str(k+1),patch,flat(h0),flat(top),uid,'wall','roofpart');roofout.append({'id':uid+'_roof_'+str(k+1),'height_abs_m':round(top+BASE,2),'rise_m':round(top-h0,2),'geometry':[coords(q) for q in polys(patch)]})
  buildingsolid=[coords(shape)];collisions.extend(buildingsolid)
  records.append({'id':uid,'address':address or 'Adresas tikslinamas','source':src,'osm_id':id if 'OSM' in src else None,'name':t.get('name',''),'year':match[1].get('statybos_metai') if over>p.area*.4 else None,'levels_osm':t.get('building:levels'),'height_m':round(h0-base,2),'roof_abs_m':round(h0+BASE,2),'ground_abs_m':round(base+BASE,2),'roof_quality':quality,'roof_patches':roofout,'geometry':buildingsolid,'center':local(rp.coords[0]),'inside_playable':shape.intersection(P).area>1,'open_canopy':uid=='B667418893','area_m2':round(shape.area,2)})
detail_env=globals().copy()
exec(compile(open('detail_model.py').read(),'detail_model.py','exec'),detail_env)
for key in ('detail_meta','obstacles','ramp_meta','textures','texture_specs','mesh_uv'):globals()[key]=detail_env[key]
# Import only exterior visual monoliths from the previous project.
exec(compile(open('monolith_model.py').read(),'monolith_model.py','exec'),globals().copy())
# Crop photo for optional ortho overlay; same boundary exactly.
ortho=Image.open('source/ortho.png').convert('RGB');bounds=((bb[0]-579875)*4,(6065375-bb[3])*4,(bb[2]-579875)*4,(6065375-bb[1])*4)
im=ortho.transform((1226,838),Image.Transform.EXTENT,bounds,Image.Resampling.BICUBIC);im.save('output/ortho_2024.jpg',quality=82)
points=Z['point_sample'];points=points[(points[:,0]>=bb[0])&(points[:,0]<=bb[2])&(points[:,1]>=bb[1])&(points[:,1]<=bb[3])];points=np.column_stack([points[:,0]-cx,points[:,2]-BASE,cy-points[:,1]]).astype(np.float32)
# Use playable geometry incl holes, not arbitrary bounding rectangle.
records.sort(key=lambda r:r['address'])
meta={'name':'de_centriukas v0.1','bounds_lks94':bb,'width_m':W,'height_m':H,'origin_lks94':[cx,cy],'vertical_datum_base_m':BASE,'playable':[coords(q) for q in polys(P)],'buildings':records,'roads':roadprops,'tunnel':{'centerline':[local(q) for q in tunnel.coords],'shape':[coords(q) for q in polys(tun_shape)],'walkable':[coords(q) for q in polys(tunall)],'floor':round(floor,3),'ceiling':round(ceil,3),'stairs':stairdata,'landings':[coords(q) for q in polys(landings)],'source':'OSM centreline and steps; dimensions and floor provisional'},'bridge':{'poly':[coords(q) for q in polys(deck)],'a':local(bridge.coords[0]),'b':local(bridge.coords[-1]),'hA':deckA,'hB':deckB,'source':'OSM bridge centreline with GRPK approach endpoints, LiDAR DSM deck, assumed width'},'ground_grid':{'nx':Nx+1,'ny':Ny+1,'p':base64.b64encode(hs.astype(np.float32).tobytes()).decode()},'points':len(points),'sources':['GRPK official building/road geometries','OpenStreetMap contributors (ODbL): address/footprints, underpass, bridge','Vilnius 2024 orthophoto','Vilnius LiDAR four LAS tiles'],'details':detail_meta,'obstacles':obstacles,'ramp':ramp_meta,'plaza_steps':plaza_steps,'revision':'V01 · Šeškinės centro fasadai, turgus ir gatvės','building_count':len(records),'roof_parts':sum(len(r['roof_patches']) for r in records)}
json.dump({k:v for k,v in meta.items() if k!='ground_grid'},open('output/map_metadata.json','w'),ensure_ascii=False,indent=2)
json.dump(records,open('output/buildings_by_address.json','w'),ensure_ascii=False,indent=2)
for m0 in meshes:
 if m0['cat'] in texture_specs and 'uv' not in m0:
  pp=np.frombuffer(base64.b64decode(m0['p']),np.float32).reshape(-1,3);ii=np.frombuffer(base64.b64decode(m0['i']),np.uint32).reshape(-1,3);m0['uv']=base64.b64encode(mesh_uv(pp,ii,m0['cat']).tobytes()).decode()
# Batch repeated passage elements by material and part name. This keeps OBJ parts
# identifiable while eliminating hundreds of separate stair draw calls in the viewer.
bufs={};merged=[]
for mo in meshes:
 if mo['group']!='tunnel' and not (mo['group']==None and mo['cat']=='lane'):merged.append(mo);continue
 key=(mo['name'],mo['cat']);buf=bufs.get(key)
 pp=np.frombuffer(base64.b64decode(mo['p']),np.float32).reshape(-1,3)
 ii=np.frombuffer(base64.b64decode(mo['i']),np.uint32)
 uv=np.frombuffer(base64.b64decode(mo['uv']),np.float32).reshape(-1,2) if 'uv' in mo else mesh_uv(pp,ii.reshape(-1,3),mo['cat'])
 if buf is None:
  buf=[dict(mo),[],[],[],0];bufs[key]=buf;merged.append(buf[0])
 buf[1].append(pp);buf[2].append(ii+buf[4]);buf[3].append(uv);buf[4]+=len(pp)
for mo,pp,ii,uv,_ in bufs.values():
 mo.update(p=base64.b64encode(np.concatenate(pp).tobytes()).decode(),i=base64.b64encode(np.concatenate(ii).astype(np.uint32).tobytes()).decode(),uv=base64.b64encode(np.concatenate(uv).astype(np.float32).tobytes()).decode())
meshes=merged
data={'meta':meta,'meshes':meshes,'pointData':base64.b64encode(points.tobytes()).decode(),'ortho':base64.b64encode(open('output/ortho_2024.jpg','rb').read()).decode(),'textures':textures,'textureSpecs':texture_specs}
json.dump(data,open('output/viewer_data.json','w'),ensure_ascii=False,separators=(',',':'))
# OBJ model, each building separately selectable, all objects include closed building shells.
with open('output/de_centriukas_v01.obj','w') as f:
 f.write('# EPSG:3346 local X east, Y elevation -156m, Z south\nmtllib de_centriukas_v01.mtl\n');n=1
 for m in meshes:
  f.write('o '+m['name'].replace(' ','_')+'\nusemtl '+m['cat']+'\n')
  pos=np.frombuffer(base64.b64decode(m['p']),np.float32).reshape(-1,3)
  inds=np.frombuffer(base64.b64decode(m['i']),np.uint32).reshape(-1,3)+n
  np.savetxt(f,pos,fmt='v %.4f %.4f %.4f');uv=np.frombuffer(base64.b64decode(m['uv']),np.float32).reshape(-1,2) if 'uv' in m else mesh_uv(pos,inds-n,m['cat']);np.savetxt(f,uv,fmt='vt %.4f %.4f');np.savetxt(f,np.repeat(inds,2,axis=1),fmt='f %d/%d %d/%d %d/%d');n+=len(pos)
with open('output/de_centriukas_v01.mtl','w') as f:
 for k,h in COL.items():
  f.write('newmtl '+k+'\nKd '+('1 1 1' if k in texture_specs else ' '.join(str(int(h[i:i+2],16)/255) for i in (1,3,5)))+'\n'+('map_Kd textures/'+k+'.jpg\n' if k in texture_specs else '')+'\n')
print('Buildings',len(records),'roof patches',meta['roof_parts'],'mesh tris',sum(len(base64.b64decode(m['i']))//12 for m in meshes),'points',len(points),flush=True)
for r in records:print(r['address'],r['id'],r['height_m'],len(r['roof_patches']),r['roof_quality'])
