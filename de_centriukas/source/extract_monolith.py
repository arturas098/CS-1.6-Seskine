"""Extract only the exterior visual meshes of the user's prior de_seskine building."""
from pathlib import Path
import base64,json,io
import numpy as np
from PIL import Image,ImageStat
from shapely.geometry import Polygon,Point
from shapely.ops import unary_union
s=Path('source/de_seskine_v03.html').read_text();i=s.index('const data=')+len('const data=');d,_=json.JSONDecoder().raw_decode(s[i:])
allowed={'SK_ROOF','M_HUSH','M_BAND','M_CAP','M_GRIT','M_SOFT','M_TWIN','M_TECH','M_SPINE','M_SINGLE','M_WING','M_DARK','M_SMOKE','M_ECRU','M_WOOD','M_RUST'}
a=[]
def enc(x):return base64.b64encode(x.tobytes()).decode()
for name,v,index,tex,_ in d['geo']:
 if name not in allowed:continue
 p=np.frombuffer(base64.b64decode(v),np.float32).reshape(-1,8)
 ii=np.frombuffer(base64.b64decode(index),np.uint16).reshape(-1,3)
 ok=np.all((p[ii,0]>12)&(p[ii,0]<43)&(p[ii,2]>-76)&(p[ii,2]<-39),axis=1)
 if name=='SK_ROOF':ok&=np.all(p[ii,1]>33,axis=1)
 i0=ii[ok]
 if not len(i0):continue
 used,idx=np.unique(i0,return_inverse=True)
 p=p[used];im=Image.open(io.BytesIO(base64.b64decode(tex))).convert('RGB');im.thumbnail((512,512));bb=io.BytesIO();im.save(bb,format='JPEG',quality=84)
 c=tuple(int(x) for x in ImageStat.Stat(im).mean)
 a.append({'cat':'mono_'+name.lower(),'p':enc(p[:,:3].astype(np.float32)),'uv':enc(np.stack([p[:,6],1-p[:,7]],axis=1).astype(np.float32)),'i':enc(idx.astype(np.uint32)),'tex':base64.b64encode(bb.getvalue()).decode(),'color':'#%02x%02x%02x'%c})
Path('source/monolith_exterior.json').write_text(json.dumps(a,separators=(',',':')))
print('exterior materials',len(a),Path('source/monolith_exterior.json').stat().st_size)
