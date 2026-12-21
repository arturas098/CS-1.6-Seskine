import json,gzip,struct,base64,numpy as np
from pathlib import Path
D=np.load('monolith_template.npz');tri=D['tri'];colors=D['colors'];materials=D['materials']
# Cut into floors and repeat one actual intermediate facade storey. Keep other portions unchanged.
P=17.0;STEP=17/6;START=P-STEP

def clip(poly,y,above):
 if len(poly)==0:return []
 out=[]
 for a,b in zip(poly,np.roll(poly,-1,axis=0)):
  va=(a[1]>=y-1e-6) if above else (a[1]<=y+1e-6);vb=(b[1]>=y-1e-6) if above else (b[1]<=y+1e-6)
  if va:out.append(a)
  if va!=vb:out.append(a+(b-a)*((y-a[1])/(b[1]-a[1])))
 return np.array(out)
def add(poly,off,co,mat,out):
 if len(poly)<3:return
 for j in range(1,len(poly)-1):
  q=np.array([poly[0],poly[j],poly[j+1]],dtype=np.float32);q[:,1]+=off
  if np.linalg.norm(np.cross(q[1]-q[0],q[2]-q[0]))<0.00005:continue
  out.append((q,co,mat))

def variant(extra):
 out=[]
 for p,co,mat in zip(tri,colors,materials):
  # Delete buried sections of basement, not used in exterior view. Preserve low entrances and foundation plinth.
  p=clip(p,-1.7,True)
  if extra==0:add(p,0,co,mat,out);continue
  add(clip(p,P,False),0,co,mat,out);add(clip(p,P,True),extra*STEP,co,mat,out)
  sect=clip(clip(p,START,True),P,False)
  for n in range(1,extra+1):add(sect,n*STEP,co,mat,out)
 return out
V={k:variant(k) for k in (0,3)};outdir=Path('v01_updates');outdir.mkdir(exist_ok=True)
raw=bytearray();counts=[]
for k in (0,3):
 counts.append(len(V[k]));raw+=struct.pack('<I',len(V[k]))
 for q,co,m in V[k]:raw+=np.round(q*100).astype('<i2').tobytes()+co.astype('u1').tobytes()
compressed=gzip.compress(bytes(raw),compresslevel=9,mtime=0); (outdir/'monolith_mesh.gz').write_bytes(compressed); (outdir/'monolith_mesh.b64').write_text(base64.b64encode(compressed).decode())
I=json.load(open('monolits.json'))
for f in I:
 e=f['extra_floors'];f['template_upper_roof']=38.639+e*STEP; f['template_top']=44.417+e*STEP;f['base_offset']=f['upper_roof_rel']-f['template_upper_roof'];f['tech_scale']=(f['top_roof_rel']-f['upper_roof_rel'])/(f['template_top']-f['template_upper_roof']);f['base_elevation_m']=f['ground_med'];f['base_offset_m']=f['base_offset'];f['floors_low_wing']=f['estimated_floors']-1;f['floors_high_wing']=f['estimated_floors'];f['source']='de_seskine v0.3 exterior geometry + LiDAR roof fit, 1997 ortho verification';f['orientation_deg']=round(float(np.degrees(f['angle'])),2)
json.dump({'source':'de_seskine v0.3 user project exterior model; relative heights fitted to official LiDAR; 1997 ortho verifies presence','floor_insertion_m':STEP,'counts':counts,'buildings':I},open(outdir/'monoliths.json','w'),ensure_ascii=False,indent=2)
# Export model exterior in local terrain coordinates (meters +X east, +Y up, +Z south). Use 5-bit RGB palette for MTL.
with open(outdir/'monoliths.obj','w') as f,open(outdir/'monoliths.mtl','w') as mtl:
 f.write('# de_centriukas v0.1 exterior monoliths, local origin matches terrain_2m.obj, +X east +Y up +Z south, Z base 156m\nmtllib monoliths.mtl\n');mtl.write('# Colors sampled from v0.3 project textures, reduced palette\n');known=set();i=1
 for b in I:
  f.write(f"o {b['label']}_{b['estimated_floors']}floors\n");c,s=np.cos(b['angle']),np.sin(b['angle']);last=None
  for q,co,mat in V[b['extra_floors']]:
   x=q[:,0]*b['sx'];n=-q[:,2]*b['sy'];y=q[:,1].copy();roof=b['template_upper_roof'];y=np.where(y>roof,roof+(y-roof)*b['tech_scale'],y)+b['base_offset']+b['ground_med']-156
   xyz=np.c_[x*c-n*s+b['x'],y,-(x*s+n*c+b['y'])]
   rgb=tuple((co.astype(int)//16*16+8).tolist());name='c_%02x%02x%02x'%rgb
   if name not in known:known.add(name);mtl.write('newmtl '+name+'\nKd '+' '.join(str(round(k/255,5)) for k in rgb)+'\nKa 0.1 0.1 0.1\nKs 0 0 0\n\n')
   if name!=last:f.write('usemtl '+name+'\n');last=name
   for v in xyz:f.write('v %.3f %.3f %.3f\n'%tuple(v))
   f.write(f'f {i} {i+1} {i+2}\n');i+=3
print('variant triangle counts',counts,'gzip size',len(compressed),'total instanced triangles',sum(counts[0 if b['extra_floors']==0 else 1] for b in I),flush=True)
for b in I:print(b['label'],b['estimated_floors'],round(b['ground_med'],2),round(b['upper_roof_rel'],2),round(b['top_roof_rel'],2),b['edge'])
