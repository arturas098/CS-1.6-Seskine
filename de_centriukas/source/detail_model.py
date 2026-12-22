# Current-day winter detail pass. Coordinates are traced on 2024 orthophoto and OSM;
# visual materials are original procedural assets informed by December reference photos.
from PIL import ImageDraw, ImageFont
from pathlib import Path
import random
rng=random.Random(30122026)
COL.update({'brick':'#a05a40','brickDark':'#854a35','concrete':'#b0aaa0','plinth':'#68665e','glass':'#455a59','glass2':'#647776','window':'#333b3d','frame':'#b5b8b2','metal':'#71868b','darkMetal':'#3e4543','pave':'#8c8a83','cycle':'#686568','curb':'#9b9990','soil':'#71634f','grass':'#666a50','puddle':'#828b8d','snow':'#bcc1bf','snowEdge':'#969995','bark':'#544b3d','twig':'#514c43','canopy':'#d0d1cc','flower':'#4c6352','petal':'#b7a09c','pot':'#53483f','white':'#d9dbd5','charcoal':'#363a3a','busRed':'#ad382e','busCream':'#c6c8c0','busSign':'#e1ba62','light':'#e3dfce','gold':'#ba8d43','tile':'#a96b45','lane':'#b8bab6','roofDark':'#555957','shutter':'#77776f','smoke':'#989e9f'})
def px(x,y):return np.array([cx+(x/1226-.5)*W,cy-(y/838-.5)*H])
def poly_px(points):return make_valid(Polygon([px(*p) for p in points])).intersection(B)
def p3(p,h):return np.array([p[0]-cx,h,cy-p[1]])
def xy3(q):return [cx+q[0],cy-q[2]]
def z_at(q):return height(*xy3(q))
def vec(a,b):return np.array(b)-np.array(a)
def unit(v):return v/(np.linalg.norm(v) or 1)
detail_batches={};obstacles=[];detail_meta={}
def batch(cat,group,name,verts,inds):
 k=(cat,group,name);v,i=detail_batches.setdefault(k,([],[]));o=len(v)//3;v.extend(np.asarray(verts).ravel().tolist());i.extend([o+j for j in inds])
def cube(center,sz,cat,group=None,name='Detail',axis=(1,0,0)):
 c=np.array(center);u=unit(np.array(axis,dtype=float));v=np.array([0.,1.,0.]);w=np.cross(u,v)
 if abs(np.dot(u,v))>.01:w=unit(np.cross(u,[0,0,1]));v=np.cross(w,u)
 else:w=unit(w)
 a,b,d=np.array(sz)/2
 p=[c+a*i*u+b*j*v+d*k*w for i,j,k in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
 batch(cat,group,name,p,[0,2,1,0,3,2,4,5,6,4,6,7,0,1,5,0,5,4,3,7,6,3,6,2,0,4,7,0,7,3,1,2,6,1,6,5])
def rod(a,b,r,cat,group=None,name='Structure',sides=5,tip=None):
 a,b=np.array(a),np.array(b);u=unit(b-a);v=unit(np.cross(u,[0,1,0] if abs(u[1])<.95 else [1,0,0]));w=np.cross(u,v);tip=r if tip is None else tip
 p=[q+rr*(v*math.cos(2*math.pi*j/sides)+w*math.sin(2*math.pi*j/sides)) for q,rr in [(a,r),(b,tip)] for j in range(sides)]
 ii=[]
 for j in range(sides):
  k=(j+1)%sides;ii.extend([j,k,k+sides,j,k+sides,j+sides])
 for j in range(1,sides-1):ii.extend([0,j+1,j,sides,sides+j,sides+j+1])
 batch(cat,group,name,p,ii)
def panel(a,b,h0,h1,cat,group=None,name='Facade',depth=.04):
 a,b=np.array(a),np.array(b);u=unit(b-a);cube(p3((a+b)/2,(h0+h1)/2),(np.linalg.norm(b-a),h1-h0,depth),cat,group,name,[u[0],0,-u[1]])
def obstacle(shape,id,lo=-100,hi=100):
 for p in polys(shape.intersection(B)):
  if p.area>.005:obstacles.append({'id':id,'poly':coords(p),'lo':lo,'hi':hi})
# Address-based solid volumes are retained; add material, facade rhythm and roof trim.
def recshape(r):
 return unary_union([Polygon([(cx+x,cy-z) for x,z in p[0]], [[(cx+x,cy-z) for x,z in h] for h in p[1:]]) for p in r['geometry']])
record_shapes={r['id']:recshape(r) for r in records}
struct=unary_union([q for id,q in record_shapes.items() if id!='B667418893'])
residential={'B228113225','B98435658','B228113228','B108409484','B98435664','B96855075','B96855062','B62958014'}
COL.update({'maximaCladding':'#c5c1ae','maximaBrown':'#704e3e','maximaBlue':'#243b86','maximaRed':'#ad342d','panelWall':'#a09787','panelJoint':'#c6bfb0','panelBase':'#86482f','balconySlab':'#969082','balconyPattern':'#8c8170','balconyGlazing':'#778582','balconyDark':'#4c5653','balconyLight':'#b8bfba'})
COL.update({'salmonRender':'#a85343','redAccent':'#833f36','warmStone':'#b8ab94','squarePaving':'#aaa193','squareBand':'#65676b','benchWood':'#a5a096','needleDark':'#364d3d','needleGreen':'#4c654d','needleLight':'#63765a','towerRed':'#a05040','towerRib':'#813c32','towerShadow':'#60352f','awningCanvas':'#b8a18e','shopBand':'#493b39','shopSignRed':'#9b3933','shopSignBlue':'#367788','shopSignBlack':'#282d2c','shopSignWhite':'#d7d4c9','manhole':'#786d59','leafLitter':'#716558'})
sign_images={}
def sign_face(center,along,outward,bottom,top,width,label,bg,fg,group):
 # Independent original sign surface; face UV fixed to the sign, without repeating imagery.
 key='sign_'+str(len(sign_images));COL[key]=bg
 sign_images[key]=(label,bg,fg)
 u=unit(np.array(along));n=unit(np.array(outward));right=np.array([-n[1],n[0]])
 if np.dot(u,right)<0:u=-u
 q=np.array(center)+n*.02
 a=q-u*width/2;b=q+u*width/2
 mesh('Decorative facade sign '+label,key,[*p3(a,bottom),*p3(b,bottom),*p3(b,top),*p3(a,top)],[0,1,2,0,2,3],group)
 meshes[-1]['uv']=base64.b64encode(np.array([[0,0],[1,0],[1,1],[0,1]],np.float32).tobytes()).decode()
oldcenter={'B107365607','B667418896','B228113227','B108319006','B29286504','B62293691'}
glazed={'B62380614','B108352965','B107365618','B1382942590'}
for m0 in meshes:
 if m0['group'] in oldcenter and m0['cat']=='wall':m0.update(cat='brick',color=COL['brick'])
 elif m0['group'] in glazed and m0['cat']=='wall':m0.update(cat='glass2',color=COL['glass2'])
 elif m0['group']=='B320530702' and m0['cat']=='wall':m0.update(cat='brickDark',color=COL['brickDark'])
 elif m0['group'] in residential and m0['cat']=='wall':m0.update(cat='panelWall',color=COL['panelWall'])
 elif m0['group'] in record_shapes and m0['cat']=='wall':m0.update(cat='concrete',color=COL['concrete'])
 if m0['group'] in oldcenter|glazed and m0['cat'] in ('roof','roofpart'):m0.update(cat='roofDark',color=COL['roofDark'])
for r in records:
 id=r['id'];q=record_shapes[id];roof=r['roof_abs_m']-BASE;base=r['ground_abs_m']-BASE;h=roof-base;old=id in oldcenter;new=id in glazed
 if id in {'B62305918','B62292809','B62292814','B320530702','B29286504'}:continue
 if id=='B667418893' or h<2.1:continue
 if old:r['facade']='red brick / white-grey frames / dark plinth'
 elif new:r['facade']='modern glazed curtain wall'
 elif id in residential:r['facade']='late Soviet precast concrete, panel joints, projecting enclosed balconies, mixed light and dark window frames; approximate reference-based arrangement'
 else:r['facade']='concrete / render, provisional'
 r['facade_status']='procedural reference-based; patchable by address'
 court_scored=[]
 for pp0 in polys(q):
  for a1,b1 in zip(pp0.exterior.coords[:-1],pp0.exterior.coords[1:]):
   a1,b1=np.array(a1),np.array(b1);L1=np.linalg.norm(b1-a1)
   if L1<4:continue
   nu=unit(b1-a1);no=np.array([-nu[1],nu[0]]);mi=(a1+b1)/2
   if pp0.contains(Point(mi+no*.08)):no=-no
   direction=np.dot(no,unit(px(560,388)-mi))
   if direction>.28:court_scored.append((direction*min(22,L1),mi))
 court_primary=max(court_scored,key=lambda a:a[0])[1] if court_scored else None
 levels=max(1,int(round(h/(3.1 if h>12 else 3.25))))
 if h>18 and r['levels_osm']:levels=min(levels,int(r['levels_osm']))
 for p in polys(q):
  for ring in [p.exterior,*p.interiors]:
   for a,b in zip(ring.coords[:-1],ring.coords[1:]):
    a,b=np.array(a),np.array(b);L=np.linalg.norm(b-a)
    if L<1.6:continue
    u=unit(b-a);n=np.array([-u[1],u[0]])
    if p.contains(Point((a+b)/2+n*.08)):n=-n
    # Red crop faces stay plain; no windows outside model.
    if not B.buffer(-.15).contains(Point((a+b)/2)):continue
    aa=a+n*.045;bb=b+n*.045
    # A distinct courtyard facade pass instead of generic repeating windows.
    squarefront=id in {'B107365607','B667418896','B228113227','B108319006'} and np.dot(n,unit(px(560,388)-(a+b)/2))>.28 and L>=4.0
    if squarefront:
     ax0=[u[0],0,-u[1]];fh=h/max(1,levels)
     render=id=='B107365607';material='salmonRender' if render else 'brick'
     panel(aa,bb,max(base-.45,min(height(*a),height(*b))-.15),base+.30,'plinth',id,'Court foundation strip',.09)
     if render:panel(aa,bb,base+.30,roof-.11,material,id,'Warm painted facade',.12)
     panel(aa,bb,roof-.13,roof+.04,'redAccent',id,'Thin parapet edge',.17)
     # Aged red brick bays, wider opaque glazing and distinct lower sign bands.
     jmax=max(1,int(round(L/3.2)));sp=L/jmax
     for j in range(jmax):
      mid=aa+u*((j+.5)*sp);ww=min(sp*.80,2.95)
      if ww<.85:continue
      for k in range(levels):
       y0=base+k*fh;lo=y0+(.30 if k==0 else fh*.20);hi=min(y0+fh-.18,y0+(2.18 if k==0 else fh*.85))
       if hi-lo<.55:continue
       if k==0 and j%4==0 and not render:hi=min(hi,base+2.10)
       # Flat closed storefront panels; no new interior or access.
       A=mid-u*ww/2+n*.095;B1=mid+u*ww/2+n*.095
       panel(A,B1,lo-.05,hi+.06,'frame',id,'Court white metal frames',.07)
       panel(A+u*.065+n*.058,B1-u*.065+n*.058,lo,hi,'glass2' if (j+k)%3 else 'window',id,'Court tinted glazing',.035)
       for fraction in ([.5] if ww<1.6 else [.33,.66]):
        C=A+u*ww*fraction+n*.10;panel(C-u*.022,C+u*.022,lo,hi,'frame',id,'Window mullion',.028)
       if k==0:
        # Muted printed display bands, similar to public reference photographs.
        C=mid+n*.18
        if j%3!=1:
         panel(C-u*ww*.47,C+u*ww*.47,lo+.09,min(lo+.61,hi-.07),'shopSignRed' if j%3==0 else 'warmStone',id,'Printed display lower panel',.04)
     if levels>1:
      panel(aa+n*.10,bb+n*.10,base+fh-.30,base+fh+.10,'redAccent' if render else 'shopBand',id,'Masonry horizontal fascia',.18)
     # Vertical rendered framing on the characteristic two-storey courtyard elevation.
     if render and L>8:
      for j in range(1,jmax,3):
       c0=aa+u*j*sp+n*.24
       panel(c0-u*.25,c0+u*.25,base+.26,roof-.05,'salmonRender',id,'Projecting red facade pilasters',.38)
      # Canvas awning on the restaurant-like frontage, purely decorative.
      for t0 in ([.29,.72] if court_primary is not None and np.linalg.norm((a+b)/2-court_primary)<.2 else []):
       mid=aa+u*L*t0;wd=min(L*.33,5.3);start=base+min(2.85,fh-.16);end=start-.46
       v=[p3(mid-u*wd/2+n*.14,start),p3(mid+u*wd/2+n*.14,start),p3(mid+u*wd/2+n*1.1,end),p3(mid-u*wd/2+n*1.1,end)]
       batch('awningCanvas',id,'Sloped beige canvas awning',v,[0,1,2,0,2,3])
       panel(mid-u*wd/2+n*1.1,mid+u*wd/2+n*1.1,end-.13,end,'awningCanvas',id,'Awning edge',.05)
     if L>=9 and (levels>1 or render) and court_primary is not None and np.linalg.norm((a+b)/2-court_primary)<.2:
      logo='BROLIŲ UŽEIGA' if render else ('DROGAS' if id=='B108319006' else 'FOTOGRAFIJA' if id=='B667418896' else 'PARDUOTUVĖ')
      bg='#713830' if render else '#397c8a' if logo=='DROGAS' else '#d3cdc1';fg='#f3e7d6' if render or logo=='DROGAS' else '#463b34'
      mid=aa+u*(L*.58)+n*.23;lo=base+min(fh-.2,2.39);hi=lo+.37
      sign_face(mid,u,n,lo,hi,min(3.9,L*.39),logo,bg,fg,id)
     r['facade']='reference-inspired courtyard façade: painted and brick pilasters, broad opaque glazing, decorative commercial sign panels, cornices'
     continue
    if old:
     panel(aa,bb,max(base-.45,min(height(*a),height(*b))-.15),base+.45,'plinth',id,'Dark foundation strip',.09)
     panel(aa,bb,roof-.19,roof+.06,'brickDark',id,'Brick cornice',.14)
    if id in residential:
     # Panel seam grid and dark reddish-brown base. Balcony and stairwell rhythm is
     # an architectural approximation of the supplied exterior reference, not a surveyed entry layout.
     base_h=min(.95,max(.5,h/levels*.3));panel(aa,bb,max(base-.45,min(height(*a),height(*b))-.15),base+base_h,'panelBase',id,'Brown apartment plinth',.12)
     ncol=max(1,int(round(L/3.05)));spacing=L/ncol;fh=h/levels
     if L<2.1:continue
     for k in range(levels):
      y0=base+k*fh;y1=y0+fh
      panel(aa+n*.035,bb+n*.035,y1-.044,y1+.025,'panelJoint',id,'Horizontal panel joints',.055)
      for j in range(ncol):
       mid=aa+u*(j+.5)*spacing;nw=min(spacing*.68,2.1)
       if nw<.65:continue
       if j>0:
        q0=aa+u*j*spacing+n*.022;panel(q0-u*.025,q0+u*.025,y0+.05,y1-.04,'panelJoint',id,'Vertical panel joints',.045)
       # Stacked protruding balcony bays on the reference-style long facades.
       is_balc=(L>=8.5 and ncol>=3 and (j==0 or j==ncol-1 or (j%4==2 and ncol>=6))) or (5.0<L<8.5 and ncol>=2 and j==0)
       clear=B.buffer(-.10).contains(Point(mid+n*1.03))
       ax0=[u[0],0,-u[1]]
       if is_balc and clear:
        # Keep balcony geometry separate from the building volume. Glazing is deliberately opaque.
        bw=min(spacing*.88,2.65);depth=.86
        cube(p3(mid+n*.40,y0+base_h*.30+.12),(bw,.22,depth),'balconySlab',id,'Projecting balcony slab',ax0)
        f0=mid+n*(depth-.015);lo=y0+.27;hi=min(y1-.21,lo+2.35)
        panel(f0-u*bw/2,f0+u*bw/2,lo,lo+.72,'balconyPattern',id,'Textured balcony apron',.12)
        panel(f0-u*bw/2,f0+u*bw/2,lo+.72,hi,'frame',id,'Balcony framing',.115)
        gl=['balconyGlazing','balconyDark','balconyLight','glass2'][(k*7+j*3+len(id))%4]
        for j0 in range(3):
         c0=f0+u*bw*((j0+.5)/3-.5)+n*.06
         panel(c0-u*(bw/6-.035),c0+u*(bw/6-.035),lo+.79,hi-.07,gl,id,'Mixed balcony glazing',.055)
        for side in (-1,1):
         end=mid+u*bw/2*side
         panel(end,end+n*depth,lo,lo+.72,'balconyPattern',id,'Balcony end panels',.11)
         panel(end+n*.07,end+n*(depth-.03),lo+.72,hi,'balconyDark' if (k+j)%4==0 else 'balconyGlazing',id,'Balcony side glazing',.08)
        continue
       # Distinct apartment and narrow stairwell window bays, decorative closed surfaces.
       ww=nw if j%5!=3 else nw*.46
       bot=y0+fh*.32;top0=y0+fh*.77
       if k==0:bot=max(bot,base+base_h+.15)
       A=mid-u*ww/2;B1=mid+u*ww/2
       panel(A,B1,bot-.05,top0+.05,'white',id,'White apartment frames',.10)
       panel(A+u*.06+n*.065,B1-u*.06+n*.065,bot,top0,'glass2' if (j+k)%6==0 else 'window',id,'Apartment window glazing',.05)
       if ww>1:panel(mid-u*.028+n*.095,mid+u*.028+n*.095,bot,top0,'white',id,'Apartment window divider',.045)
       if k==0 and j%5==3 and L>12:
        C0=mid+n*.04
        panel(C0-u*.59,C0+u*.59,y0+.02,min(y1-.15,y0+2.05),'charcoal',id,'Closed decorative lobby facade',.12)
        cube(p3(C0+n*.25,min(y1-.05,y0+2.18)),(1.7,.15,.65),'balconySlab',id,'Entry canopy detail',ax0)
     continue
    if new:
     ncol=max(1,int(L/1.48));pitchx=L/ncol
     for k in range(levels):
      y0=base+h*k/levels;y1=base+h*(k+1)/levels
      panel(aa,bb,y0+.11,y1-.42,'glass',id,'Curtain glazing',.10)
      panel(aa+n*.04,bb+n*.04,y1-.41,y1-.10,'frame',id,'Horizontal spandrel',.12)
      for j in range(ncol+1):
       c=aa+u*j*pitchx+n*.07
       panel(c-u*.035,c+u*.035,y0+.05,y1-.08,'darkMetal',id,'Glass mullions',.075)
     continue
    ncol=max(1,int(L/(2.4 if old else 3.3)));spacing=L/ncol
    for k in range(levels):
     y0=base+k*h/levels;floorH=h/levels
     if old and k==0:bottom=y0+.75;top=min(y0+floorH-.32,bottom+1.85)
     else:bottom=y0+floorH*.28;top=y0+floorH*.80
     if top-bottom<.5:continue
     for j in range(ncol):
      mid=aa+u*((j+.5)*spacing)
      # no panes on very short return walls
      ww=min(spacing*.68,2.1 if old else 1.65)
      if ww<.60:continue
      A=mid-u*ww/2;B1=mid+u*ww/2
      isdoor=old and k==0 and j%5==2 and L>12
      if isdoor:bottom=y0+.10;top=max(top,bottom+1.97)
      panel(A,B1,bottom-.07,top+.07,'frame',id,'Door frames' if isdoor else 'Window frames',.10)
      panel(A+u*.075+n*.065,B1-u*.075+n*.065,bottom,top,'glass2' if old and j%7==1 else 'window' if old else 'glass',id,'Door glazing' if isdoor else 'Window glass',.055)
      panel(mid-u*.028+n*.11,mid+u*.028+n*.11,bottom,top,'frame',id,'Window mullion',.04)
      if old and id=='B108319006' and k==0 and 5<L<26:
       for jj in range(1,5):
        bar=A+u*ww*jj/5+n*.135;panel(bar-u*.012,bar+u*.012,bottom,top,'darkMetal',id,'Protective grilles',.027)
       panel(A+n*.135,B1+n*.135,(bottom+top)/2-.02,(bottom+top)/2+.02,'darkMetal',id,'Protective grilles',.03)
# MAXIMA X, Dūkštų g. 1. Its visible front is a retail facade, not an apartment block.
mxid='B320530702';mxr=next(r for r in records if r['id']==mxid);mxq=record_shapes[mxid]
mxbase=mxr['ground_abs_m']-BASE;mxroof=mxr['roof_abs_m']-BASE;mxh=mxroof-mxbase
mxr['facade']='MAXIMA X retail front: light horizontal cladding, dark brown lower frontage, opaque display glazing, horizontal canopy and sign; reference-based approximation'
mxr['facade_status']='visual reference from user; closed commercial volume'
front=[]
for p0 in polys(mxq):
 for a,b in zip(p0.exterior.coords[:-1],p0.exterior.coords[1:]):
  a,b=np.array(a),np.array(b);d0=b-a;L=np.linalg.norm(d0)
  if L<1.6:continue
  u=unit(d0);n=np.array([-u[1],u[0]])
  if p0.contains(Point((a+b)/2+n*.08)):n=-n
  if not B.buffer(-.15).contains(Point((a+b)/2)):continue
  aa=a+n*.065;bb=b+n*.065;toplo=mxbase+mxh*.40
  panel(aa,bb,toplo,mxroof-.12,'maximaCladding',mxid,'Cream retail cladding',.14)
  for yy in np.arange(toplo+.78,mxroof-.2,.82):panel(aa+n*.08,bb+n*.08,yy-.018,yy+.018,'maximaBrown',mxid,'Horizontal cladding seam',.028)
  for j in np.arange(2.5,L,4.0):
   C=aa+u*j+n*.08;panel(C-u*.014,C+u*.014,toplo,mxroof-.12,'maximaBrown',mxid,'Vertical cladding seam',.026)
  score=np.dot(n,unit(np.array([cx,cy])-(a+b)/2))*L
  front.append((score,a,b,u,n))
_,a,b,u,n=max(front,key=lambda x:x[0]);L=np.linalg.norm(b-a);ax0=[u[0],0,-u[1]]
# Arrange the glazed frontage and a projecting awning on the visually exposed facade.
if np.dot(u,np.array([1.,0.]))<0:a,b=b,a;u=-u;ax0=[u[0],0,-u[1]]
aa=a+u*(L*.46)+n*.16;bb=b-u*.45+n*.16;mid=(aa+bb)/2
panel(aa,bb,mxbase+.10,mxbase+mxh*.36,'window',mxid,'Dark display glazing',.10)
for j in np.linspace(0,1,7):
 C=aa+(bb-aa)*j+n*.10;panel(C-u*.035,C+u*.035,mxbase+.1,mxbase+mxh*.36,'darkMetal',mxid,'Display glazing framework',.065)
cube(p3(mid+n*.42,mxbase+mxh*.40),(np.linalg.norm(bb-aa)+.6,.33,1.05),'maximaBrown',mxid,'Brown front canopy',ax0)
# Left-side brown vertical cladding strip.
panel(a+n*.12,a+u*1.35+n*.12,mxbase-.12,mxroof+.16,'maximaBrown',mxid,'Brown corner feature',.19)
# Original simple block-letter version of the storefront name; no Street View image embedded.
atlas={'M':['10001','11011','10101','10101','10001','10001','10001'],'A':['01110','10001','10001','11111','10001','10001','10001'],'X':['10001','10001','01010','00100','01010','10001','10001'],'I':['111','010','010','010','010','010','111']}
letter_center=a+u*L*.71+n*.25
# Front text direction flipped if outward-facing normal requires it.
if np.cross(np.r_[u,0],np.r_[n,0])[2]>0:u=-u
for k,ch in enumerate('MAXIMA'):
 for row,pattern in enumerate(atlas[ch]):
  for j,on in enumerate(pattern):
   if on=='1':
    point=letter_center+u*((k-2.5)*.81+(j-(len(pattern)-1)/2)*.13)
    yy=mxbase+mxh*.72+(.39-row*.13)
    panel(point-u*.059,point+u*.059,yy-.059,yy+.059,'maximaRed' if ch=='X' else 'maximaBlue',mxid,'MAXIMA storefront lettering',.065)
# IKI parking-facing facade: original materials based on user's photograph.
ikiid='B29286504';iki=record_shapes[ikiid];r0=next(r for r in records if r['id']==ikiid)
base0=r0['ground_abs_m']-BASE;roof0=r0['roof_abs_m']-BASE
COL.update({'ikiGreen':'#70ad54','ikiGreenDark':'#438d46','ikiSilver':'#a9b5b1','ikiSignWhite':'#e2e4d7','ikiEntry':'#455753'})
r0['facade']='IKI parking frontage: silver ribbed cladding, green upper panel band, brick lower wall and stylized roof logo; photo-based approximation'
r0['facade_status']='visual reference from user; closed commercial volume'
target=Point(px(743,555));edges=[]
for p0 in polys(iki):
 for aa,bb1 in zip(p0.exterior.coords[:-1],p0.exterior.coords[1:]):
  aa,bb1=np.array(aa),np.array(bb1);L=np.linalg.norm(bb1-aa)
  if L<2:continue
  u0=unit(bb1-aa);n0=np.array([-u0[1],u0[0]]);mid=(aa+bb1)/2
  if p0.contains(Point(mid+n0*.1)):n0=-n0
  if n0[0]<.55 and np.dot(n0,unit(np.array(target.coords[0])-mid))<.55:continue
  edges.append((L,aa,bb1,u0,n0,mid))
  # Follow the upper LiDAR parcel where it reaches this facade.
  top0=roof0
  for patch in r0['roof_patches']:
   pq=unary_union([Polygon([(cx+x,cy-z) for x,z in pg[0]]) for pg in patch['geometry']])
   if pq.distance(Point(mid))<4.2 and pq.area>80:top0=max(top0,patch['height_abs_m']-BASE)
  lo=base0+2.55;hi=top0-.13
  if hi-lo<.25:continue
  aa1=aa+n0*.10;bb2=bb1+n0*.10
  panel(aa1,bb2,lo,hi,'ikiSilver',ikiid,'Silver corrugated retail panel',.18)
  for yy in np.arange(lo+.12,hi-.04,.20):panel(aa1+n0*.1,bb2+n0*.1,yy-.018,yy+.018,'concrete',ikiid,'Metal cladding ribs',.035)
  if L>10:
   # Green panels towards one end of the facade with pale upper portions.
   st=aa+u0*L*.12+n0*.235;en=aa+u0*L*.57+n0*.235
   panel(st,en,lo+.18,hi-.16,'ikiGreen',ikiid,'Green retail fascia',.09)
   panel(st+n0*.055,en+n0*.055,hi-.74,hi-.16,'ikiSignWhite',ikiid,'Light upper fascia',.035)
   for jj in np.linspace(0,1,7):
    C=st+(en-st)*jj+n0*.06;panel(C-u0*.035,C+u0*.035,lo+.18,hi-.16,'ikiGreenDark',ikiid,'Fascia panel joins',.05)
   st=aa+u0*L*.16+n0*.13;en=aa+u0*L*.86+n0*.13
   panel(st,en,base0+.12,base0+2.36,'ikiEntry',ikiid,'Opaque retail storefront',.16)
   for jj in np.linspace(0,1,max(3,int(L/2.5))):
    C=st+(en-st)*jj+n0*.085;panel(C-u0*.028,C+u0*.028,base0+.12,base0+2.36,'frame',ikiid,'Storefront frames',.05)
   panel(aa+n0*.16,bb1+n0*.16,base0+2.39,base0+2.58,'brickDark',ikiid,'Brick storefront trim',.24)
# Courtyard side: visually separate the older red brick volume and dark shop fascia from the parking-facing IKI signage.
for p0 in polys(iki):
 for aa,bb1 in zip(p0.exterior.coords[:-1],p0.exterior.coords[1:]):
  aa,bb1=np.array(aa),np.array(bb1);L=np.linalg.norm(bb1-aa)
  if L<4.2:continue
  u0=unit(bb1-aa);n0=np.array([-u0[1],u0[0]]);mid=(aa+bb1)/2
  if p0.contains(Point(mid+n0*.1)):n0=-n0
  if n0[0]>.25 or np.dot(n0,unit(px(560,388)-mid))<.4:continue
  localg=height(*mid);lo=max(base0-.2,min(localg,base0+.4));hi=min(roof0-.38,lo+2.4)
  a1=aa+n0*.13;b1=bb1+n0*.13
  panel(a1,b1,lo+.22,hi,'window',ikiid,'Red-brick court display glazing',.15)
  panel(a1+n0*.08,b1+n0*.08,lo+.22,lo+.57,'shopSignRed',ikiid,'Red display apron',.07)
  for j in np.linspace(0,1,max(2,int(L/2.1)+1)):
   c0=a1+(b1-a1)*j+n0*.10;panel(c0-u0*.035,c0+u0*.035,lo+.26,hi,'frame',ikiid,'Court display frames',.06)
  panel(a1+n0*.06,b1+n0*.06,hi,hi+.42,'redAccent',ikiid,'Red retail fascia',.20)
  if L>8:sign_face(mid+n0*.26,u0,n0,hi+.04,hi+.37,min(3.7,L*.43),'VIZIA','#922c31','#f5e8e4',ikiid)
# White raised sign box with green original block lettering, readable on both sides.
_,aa,bb1,u0,n0,mid=max(edges,key=lambda v:v[0]);ax=[u0[0],0,-u0[1]]
logo=mid-n0*2.7+u0*3.4;logo_base=roof0
for patch in r0['roof_patches']:
 pq=unary_union([Polygon([(cx+x,cy-z) for x,z in pg[0]], [[(cx+x,cy-z) for x,z in hole] for hole in pg[1:]]) for pg in patch['geometry']])
 if pq.covers(Point(logo)):logo_base=max(logo_base,patch['height_abs_m']-BASE)

cube(p3(logo,logo_base+.24),(2.65,.48,1.8),'concrete',ikiid,'Roof sign support',ax)
cube(p3(logo,logo_base+1.52),(3.10,2.1,1.12),'ikiSignWhite',ikiid,'White IKI roof sign',ax)
glyph={'I':['111','010','010','010','010','010','111'],'K':['10001','10010','10100','11000','10100','10010','10001']}
for sg in (-1,1):
 uu=np.array([-n0[1],n0[0]])*sg
 for k,ch in enumerate('IKI'):
  for j,row in enumerate(glyph[ch]):
   for i,on in enumerate(row):
    if on=='1':
     point=logo+uu*((k-1)*.86+(i-(len(row)-1)/2)*.15)+n0*sg*.58
     yy=logo_base+1.52+.49-j*.16
     panel(point-uu*.069,point+uu*.069,yy-.075,yy+.075,'ikiGreenDark',ikiid,'IKI roof lettering',.033)
# Uniform parking and its curb, plus paved central public space traced from ortho.
# Diffuse materials distinguish sidewalk, asphalt, bicycle path, lawn/soil.
plaza=poly_px([(214,409),(273,397),(300,404),(432,391),(460,354),(500,330),(517,298),(552,300),(621,337),(663,354),(721,338),(767,342),(875,340),(891,363),(908,409),(881,420),(771,420),(760,440),(743,490),(745,604),(762,630),(786,666),(765,686),(600,704),(575,693),(575,653),(577,579),(571,486),(537,456),(513,431),(491,407),(457,411),(373,429),(358,452),(204,462)])
plaza=plaza.union(poly_px([(401,153),(434,151),(457,185),(489,208),(532,230),(555,276),(535,299),(510,271),(469,248),(444,235),(423,203),(404,188)]))
plaza=plaza.union(poly_px([(564,659),(599,656),(601,704),(570,707)]))
garden=poly_px([(526,380),(560,352),(591,400),(554,426)])
market_shape=record_shapes['B667418893']
paths=[];cycles=[];soilpaths=[]
for w in osm['ways']:
 t0=w['tags'];xy=w['xy'];hw=t0.get('highway')
 if len(xy)<2 or hw not in ('path','footway','pedestrian','cycleway','steps') or t0.get('bridge') or t0.get('tunnel') or t0.get('layer') in ('-1','1') or hw=='steps' or str(w['id'])=='353917638':continue
 l=LineString(xy)
 try:width=float(t0.get('width') or (2.8 if hw=='cycleway' else 2.0 if hw in ('path','footway') else 4.))
 except:width=2.
 shape=l.buffer(min(width,6)/2,cap_style=2,join_style=2).intersection(B)
 if not shape.area:continue
 if hw=='cycleway' or t0.get('segregated')=='yes':cycles.append(shape)
 elif t0.get('surface') in ('ground','dirt','earth','unpaved'):soilpaths.append(shape)
 else:paths.append(shape)
# Wider sidewalk traces along the main street and center access.
manual=[([(137,482),(137,430),(163,368),(199,305),(227,258),(292,199),(348,165),(403,151)],2.3), ([(166,535),(204,590),(266,641),(329,683),(388,699),(477,705),(562,701)],2.5), ([(605,706),(732,699),(864,692),(950,674)],2.6), ([(793,142),(814,191),(836,216)],2.7), ([(897,345),(913,386),(939,468),(959,521),(980,582),(1000,628)],3.0), ([(1057,152),(1079,226),(1110,323),(1144,417),(1177,530),(1206,608)],2.5)]
for line0,wd in manual:paths.append(LineString([px(*p) for p in line0]).buffer(wd/2,cap_style=2,join_style=2).intersection(B))
obscure=unary_union([struct.buffer(.03),road_union,parking_union,holes,garden])
pave_union=unary_union([plaza,*paths,market_shape]).difference(obscure).intersection(B)
cycle_union=unary_union(cycles).difference(unary_union([struct,road_union,parking_union,holes,garden])).intersection(B)
square_zone=Point(px(560,388)).buffer(48).intersection(plaza.buffer(4)).intersection(pave_union).difference(cycle_union)
drape('Central square worn slabs','squarePaving',square_zone,.151)
drape('Pedestrian network','pave',pave_union.difference(cycle_union).difference(square_zone),.15)
# Dark inset granite pattern in the public square, stylized from the panorama.
for k,line0 in enumerate([[(457,397),(530,380),(560,352),(622,337),(704,343)],[(526,380),(554,426),(572,471)],[(560,352),(535,300),(510,271)],[(591,400),(655,397),(745,394)]]):
 stripe=LineString([px(*x) for x in line0]).buffer(.18,cap_style=2,join_style=2).intersection(square_zone)
 drape('Dark inlaid paving stripe '+str(k),'squareBand',stripe,.174)
border=garden.boundary.buffer(.35).difference(garden).intersection(square_zone)
drape('Dark stone border around planter','squareBand',border,.174)

drape('Cycle paths','cycle',cycle_union,.145)
drape('Dirt paths','soil',unary_union(soilpaths).difference(obscure).intersection(B),.10)
# Curb edging as thin rings, not painted parking stalls.
if parking:
 curbgeom=parking_union.boundary.buffer(.115,cap_style=2,join_style=2).difference(road_union.buffer(.45)).difference(struct).intersection(B)
 drape('Parking curb','curb',curbgeom,.195)
# Bridge dual side paths on the upper deck, leaving clear vehicle lanes.
ba,bb0=np.array(bridge.coords[0]),np.array(bridge.coords[-1]);bu=unit(bb0-ba);bn=np.array([-bu[1],bu[0]])
for sign in [-1,1]:
 q=LineString([ba+bn*9.15*sign,bb0+bn*9.15*sign]).buffer(2.0,cap_style=2).intersection(deck)
 surf('Bridge pedestrian path','pave',q,lambda x,y:deckh(x,y)+.055,'bridge')
 q=LineString([ba+bn*7.12*sign,bb0+bn*7.12*sign]).buffer(.09,cap_style=2).intersection(deck)
 surf('Bridge curb','curb',q,lambda x,y:deckh(x,y)+.12,'bridge')
# Lane dashes only on street carriageways; parking remains a uniform surface.
for line0 in [[(843,0),(866,72),(887,129),(905,189),(930,258),(954,329),(982,402),(1011,482),(1037,557),(1062,633),(1095,728),(1132,838)],[(898,0),(919,63),(942,127),(965,200),(990,273),(1018,345),(1043,423),(1072,502),(1093,570),(1123,653),(1158,749),(1190,838)],[(188,455),(183,392),(206,313),(244,246),(310,190),(365,160),(432,142),(562,133),(760,115),(974,101),(1170,86)]]:
 l=LineString([px(*p) for p in line0])
 for j in np.arange(2,l.length-2,7):
  a0=l.interpolate(j);b0=l.interpolate(min(j+3.1,l.length));q=LineString([a0,b0]).buffer(.057,cap_style=2).intersection(road_union).difference(deck).intersection(B)
  if q.area>.03:surf('Road lane dash','lane',q,lambda x,y:height(x,y)+.105)
# Central raised planter with winter soil, ribbed red landmark and slatted benches.
drape('Winter planter soil','leafLitter',garden,.18)
curb=garden.boundary.buffer(.14,cap_style=2,join_style=2)
prism('Low stone planter edge',curb,lambda x,y:height(x,y)+.04,lambda x,y:height(x,y)+.30,'fountain','warmStone','portalCap')
c=px(560,388);y=height(*c)+.17;center=p3(c,y);rot=unit(p3(px(591,400),y)-center);rot[1]=0;rot=unit(rot);ort=np.cross(rot,[0,1,0])
# Two thick, close-set red shafts with deep decorative fluting; total model height retained.
for sign in [-1,1]:
 o=rot*sign*.43
 cube(center+o+[0,5.74,0],(.67,11.48,.89),'towerRed','fountain','Red rectangular tower shaft',rot)
 for side in (-1,1):
  for j in range(7):
   cube(center+o+rot*(j-3)*.080+ort*side*.454+[0,6.12,0],(.034,10.05,.055),'towerRib','fountain','Vertical red fluting',rot)
 cube(center+o+[0,11.62,0],(.94,.28,1.04),'towerRed','fountain','Projecting shaft cap',rot)
 cube(center+o+[0,11.80,0],(1.02,.08,1.12),'redAccent','fountain','Dark cap trim',rot)
# Dark recessed strip, no open climbable space.
cube(center+[0,5.75,0],(.27,11.4,.70),'towerShadow','fountain','Deep central dark recess',rot)
cube(center+[0,11.98,0],(1.61,.14,.42),'towerRed','fountain','Top joining detail',rot)
for a0,b0 in zip(list(garden.exterior.coords)[:4],list(garden.exterior.coords)[1:5]):
 a0,b0=np.array(a0),np.array(b0);u0=unit(b0-a0);n0=np.array([-u0[1],u0[0]])
 if garden.contains(Point((a0+b0)/2+n0*.2)):n0=-n0
 for t0 in [.23,.71]:
  pp=a0+(b0-a0)*t0+n0*.57;g0=height(*pp);ax0=[u0[0],0,-u0[1]]
  # Slatted seat and backrest made as separate weathered grey timber strips.
  for j in range(4):cube(p3(pp+n0*(j-1.5)*.117,g0+.45),(2.15,.048,.095),'benchWood','fountain','Slatted bench seat',ax0)
  for j in range(4):cube(p3(pp-n0*.24-n0*j*.022,g0+.62+j*.107),(2.15,.073,.047),'benchWood','fountain','Slatted bench back',ax0)
  for sign0 in [-1,1]:
   e=pp+u0*.80*sign0
   cube(p3(e,g0+.22),(.115,.44,.44),'darkMetal','fountain','Bench cast metal supports',ax0)
   rod(p3(e-n0*.24,g0+.39),p3(e-n0*.31,g0+.97),.042,'darkMetal','fountain','Bench back supports')
  if t0==.23:
   e=pp+u0*1.45;hh=height(*e)
   rod(p3(e,hh+.06),p3(e,hh+.74),.17,'charcoal','fountain','Small round litter bin',10)
   rod(p3(e,hh+.74),p3(e,hh+.78),.195,'darkMetal','fountain','Litter bin rim',10)
# Generic manhole texture meshes and small repairs in the existing paved field.
for j,(xx,zz) in enumerate([(508,404),(609,383),(588,439),(647,365),(495,343),(572,452),(635,410)]):
 p0=px(xx,zz)
 if square_zone.contains(Point(p0)):
  h0=height(*p0)+.182;rod(p3(p0,h0-.015),p3(p0,h0),.30,'manhole','fountain','Weathered round utility cover',16)
obstacle(Point(c).buffer(.82,cap_style=3),'fountain tower',y,y+12.4)
detail_meta['fountain']={'center':local(c),'height_m':12.5,'status':'Stylized red fluted shafts, winter planter and slatted benches, based on public 2024/2026 panorama appearance'}
# Steel pedestrian ramp beside Ukmerges. Ground and deck independent.
ramp_line=path(353917638);rp=[np.array(p) for p in ramp_line.coords];ramp_len=ramp_line.length
start=height(*rp[0]);finish=height(*rp[-1]);start=max(start,15.75);finish=max(finish,10.3)
# Fit landing to upper approach, which is on slope, using a short transition before ramp.
ramp_points=[]
for j in np.linspace(0,ramp_len,max(2,math.ceil(ramp_len/2.5)+1)):
 pt=np.array(ramp_line.interpolate(j).coords[0]);yy=start+(finish-start)*j/ramp_len
 ramp_points.append((pt,yy))
ramp_meta={'points':[[*local(q),round(y0,3)] for q,y0 in ramp_points],'width_m':2.65,'source':'OSM alignment + visual reference; deck levels approximate'}
for i,((a0,h0),(b0,h1)) in enumerate(zip(ramp_points,ramp_points[1:])):
 u=unit(b0-a0);n=np.array([-u[1],u[0]])
 a3,b3=p3(a0,h0),p3(b0,h1)
 verts=[p3(a0+n*1.35,h0),p3(b0+n*1.35,h1),p3(b0-n*1.35,h1),p3(a0-n*1.35,h0)]
 batch('metal','ramp','Ramp deck',verts,[0,1,2,0,2,3])
 for sign in [-1,1]:
  A=p3(a0+n*1.39*sign,h0);B0=p3(b0+n*1.39*sign,h1)
  rod(A-[0,.36,0],B0-[0,.36,0],.11,'metal','ramp','Steel lower chords')
  rod(A+[0,1.08,0],B0+[0,1.08,0],.045,'metal','ramp','Top handrail')
  rod(A,B0,.055,'metal','ramp','Steel sill')
  rod(A-[0,.35,0],A+[0,1.1,0],.055,'metal','ramp','Railing uprights')
  rod(A-[0,.35,0] if i%2 else A+[0,.79,0],B0+[0,.79,0] if i%2 else B0-[0,.35,0],.046,'metal','ramp','Diagonal braces')
 if i%3==0:
  for sign in [-1,1]:
   pp=a0+n*.97*sign;g0=height(*pp)
   if h0-g0>.8:rod(p3(pp,g0),p3(pp,h0-.30),.14,'metal','ramp','Supporting columns',6)
  rod(p3(a0+n*1.4,h0-.31),p3(a0-n*1.4,h0-.31),.12,'metal','ramp','Transverse beam')
# Raised transition to the upper landing, seamlessly connects the terrain path.
app=path(108352961);end=np.array(app.coords[-1]);begin=np.array(app.interpolate(max(0,app.length-8)).coords[0]);
transition=LineString([begin,end]);th0=height(*begin)
def transh(x,y):return th0+(start-th0)*transition.project(Point(x,y))/transition.length
surf('Ramp upper transition','pave',transition.buffer(1.32,cap_style=2),transh,'ramp')
ramp_meta['points']=[[ *local(begin),round(th0,3)],*ramp_meta['points']]
detail_meta['ramp']={'center':local(rp[1]),'height_start':start,'height_end':finish}
# Tunnel visual details: long orange tiled walls, handrails, storefronts, lamps.
ta,tb=np.array(tunnel.coords[0]),np.array(tunnel.coords[-1]);tu=unit(tb-ta);tn=np.array([-tu[1],tu[0]])
for i in np.arange(1.3,tunnel.length-1.6,3.9):
 center0=ta+tu*i
 cube(p3(center0,ceil-.075),(1.36,.10,.26),'light','tunnel','Ceiling fluorescent',p3(ta+tu,0)-p3(ta,0))
for i in np.arange(2.4,tunnel.length-3,3.4):
 mid=ta+tu*i+tn*1.97
 a0=mid-tu*1.36;b0=mid+tu*1.36
 panel(a0,b0,floor+.07,floor+.68,'gold','tunnel','Shopfront plinth',.075)
 panel(a0,b0,floor+.68,ceil-.18,'frame','tunnel','Shopfront frame',.08)
 panel(a0+tu*.10-tn*.075,b0-tu*.10-tn*.075,floor+.77,ceil-.25,'shutter' if int(i)%3==0 else 'window','tunnel','Closed shop glazing / shutter',.04)
 post=mid-tn*.10;panel(post-tu*.028,post+tu*.028,floor+.7,ceil-.18,'frame','tunnel','Shopfront mullion',.035)
for j,(a0,b0,sh0) in enumerate(stdefs):
 a0,b0=np.array(a0),np.array(b0);u0=unit(b0-a0);n0=np.array([-u0[1],u0[0]]);h0=height(*a0)
 for sign in [-1,1]:
  A=p3(a0+n0*1.77*sign,h0+.79);end=b0-u0*2.7;B0=p3(end+n0*1.77*sign,floor+(.79+2.7*(h0-floor)/np.linalg.norm(b0-a0)))
  rod(A,B0,.035,'darkMetal','tunnel','Stair handrail')
  for t0 in np.linspace(.08,.94,8):
   C=A*(1-t0)+B0*t0;rod(C,C+p3(n0*.23*sign,-.10)-p3([0,0],0),.022,'darkMetal','tunnel','Wall-mounted rail bracket')
# Canvas market roofs: fitted gabled segments, steel frame, counters and flower pots.
# Two canopy arms trace the white roofs visible on orthophoto; no closed solid shell.
def tent_segment(a0,b0,wd,group='B667418893'):
 a0,b0=np.array(a0),np.array(b0);u0=unit(b0-a0);nn=np.array([-u0[1],u0[0]]);L=np.linalg.norm(b0-a0);mid=(a0+b0)/2;h0=height(*mid);eave=h0+2.55;ridge=eave+.85
 A=p3(a0+nn*wd/2,eave);B0=p3(b0+nn*wd/2,eave);C=p3(b0-nn*wd/2,eave);D0=p3(a0-nn*wd/2,eave);E=p3(a0,ridge);F=p3(b0,ridge)
 batch('canopy',group,'White market tent roof',[A,B0,F,E,D0,C],[0,1,2,0,2,3,3,2,5,3,5,4,0,3,4,1,5,2])
 rod(E,F,.06,'metal',group,'Market ridge pole')
 for k in np.linspace(0,1,max(2,math.ceil(L/3.5)+1)):
  pos=a0+(b0-a0)*k
  for sign in [-1,1]:
   p0=pos+nn*wd/2*sign
   rod(p3(p0,height(*p0)),p3(p0,eave),.046,'metal',group,'Steel tent uprights')
   rod(p3(p0,eave),p3(pos,ridge),.04,'metal',group,'Rafters')
   rod(p3(a0+nn*wd/2*sign,eave),p3(b0+nn*wd/2*sign,eave),.035,'metal',group,'Eave beam')
  cube(p3(pos,eave-.16),(1.1,.07,.17),'light',group,'Market strip lights',p3(a0+u0,0)-p3(a0,0))
 for j in np.arange(1.3,L-1,2.7):
  for sign in [-1,1]:
   pp=a0+u0*j+nn*(wd/2-.63)*sign;g0=height(*pp);axis=p3(a0+u0,0)-p3(a0,0)
   cube(p3(pp,g0+.43),(2.18,.86,.96),'pot',group,'Flower sales counter',axis)
   cube(p3(pp,g0+.90),(2.25,.12,1.04),'frame',group,'Counter top',axis)
   shape=Polygon([pp+u0*x+nn*z for x,z in [(-1.1,-.5),(1.1,-.5),(1.1,.5),(-1.1,.5)]])
   obstacle(shape,'flower counter',g0,g0+1.65)
   for k in range(5):
    q0=pp+u0*(k-2)*.38+nn*rng.uniform(-.17,.17)
    cube(p3(q0,g0+1.13),(.23,.36,.25),'pot',group,'Pots',axis)
    rod(p3(q0,g0+1.26),p3(q0+nn*.06,g0+1.61),.13,'flower',group,'Flowers',5,.20)
    if k%2==0:cube(p3(q0,g0+1.61),(.27,.12,.27),'white' if k%4 else 'petal',group,'Blossoms',axis)
for a0,b0,wd in [((266,523),(291,570),7.2),((291,570),(348,620),7.2),((357,507),(328,557),6.2),((328,557),(355,594),6.0)]:
 tent_segment(px(*a0),px(*b0),wd)
detail_meta['market']={'center':local(px(302,568)),'open_canopy':True,'status':'roof alignment traced, frames / stalls inferred from personal photos'}
# Transit stop shelters; current Vilnius bus inspired original geometry, closed solid.
for loc0 in [(976,525),(1059,330)]:
 pp=px(*loc0);h0=height(*pp);ax=unit(p3(px(loc0[0]+14,loc0[1]+42),0)-p3(pp,0));n0=np.cross(ax,[0,1,0]);c0=p3(pp,h0)
 cube(c0+[0,2.55,0],(7.0,.14,1.8),'metal','stop','Bus shelter roof',ax)
 for sign in [-1,1]:
  for off in [-.76,.76]:
   p0=c0+ax*2.9*sign+n0*off;rod(p0,p0+[0,2.56,0],.057,'darkMetal','stop','Shelter posts')
 cube(c0+n0*.80+[0,1.28,0],(6.7,2.25,.065),'glass2','stop','Shelter glazing',ax)
 cube(c0+n0*.45+[0,.52,0],(3.2,.12,.44),'concrete','stop','Bench',ax)
 rod(c0+ax*4,c0+ax*4+[0,3.2,0],.05,'metal','stop','Stop sign')
 cube(c0+ax*4+[0,2.9,0],(.48,.62,.08),'metal','stop','Bus stop sign',ax)
# Standing bus, on west side Ukrmerges street. longitudinal alignment from ortho.
bp0=px(1002,524);ax=unit(p3(px(987,479),0)-p3(bp0,0));n0=np.cross(ax,[0,1,0]);y0=height(*bp0);bc=p3(bp0,y0)
# 12m rigid vehicle. original bus mesh with two tone panels, windows, closed doors.
cube(bc+[0,1.60,0],(12.0,2.58,2.55),'busCream','bus','Solid bus body',ax)
cube(bc+[0,.88,0],(12.04,.94,2.59),'busRed','bus','Red skirt',ax)
cube(bc+[0,2.92,0],(11.9,.26,2.47),'busRed','bus','Red roof trim',ax)
for side in [-1,1]:
 for j in range(6):
  c0=bc+ax*(-4.8+j*1.80)+n0*1.30*side
  cube(c0+[0,2.06,0],(1.58,1.12,.055),'window','bus','Tinted passenger window',ax)
  if side==1 and j in [1,4]:
   cube(c0+[0,1.57,0],(1.42,2.27,.065),'charcoal','bus','Closed double doors',ax)
   cube(c0+n0*.05+[0,1.94,0],(.62,1.23,.035),'glass','bus','Door glazing',ax)
 for k in [-3.6,3.75]:
  q0=bc+ax*k+n0*1.22*side
  rod(q0+[0,.46,0],q0+n0*.16*side+[0,.46,0],.48,'charcoal','bus','Wheels',12)
  rod(q0+n0*.165*side+[0,.46,0],q0+n0*.18*side+[0,.46,0],.245,'metal','bus','Wheel hubs',10)
for sign in [-1,1]:
 c0=bc+ax*6.02*sign
 cube(c0+[0,2.10,0],(.07,1.14,2.31),'window','bus','Windscreens',ax)
 for off in [-.89,.89]:cube(c0+n0*off+[0,.77,0],(.10,.28,.40),'light' if sign==1 else 'busRed','bus','Head and tail lights',ax)
# Illuminated 3G destination sign, constructed from solid 5x7 dot lettering.
glyphs={'3':['11111','00001','00001','01111','00001','00001','11111'],'G':['01110','10001','10000','10111','10001','10001','01110']}
front=bc+ax*6.08+[0,2.84,0];cube(front,(.08,.32,1.80),'charcoal','bus','Destination display',ax)
for k,ch in enumerate('3G'):
 for j,row in enumerate(glyphs[ch]):
  for i,on in enumerate(row):
   if on=='1':cube(front+ax*.055+n0*(-.23+k*.24+(i-2)*.035)+[0,(3-j)*.033,0],(.018,.022,.024),'busSign','bus','3G destination lettering',ax)
obstacle(Polygon([xy3(bc+ax*x+n0*z) for x,z in [(-6,-1.30),(6,-1.30),(6,1.30),(-6,1.30)]]),'3G bus',y0,y0+3.2)
detail_meta['bus']={'center':local(bp0),'smoke_origin':(bc-ax*6.25+[0,.68,0]).tolist(),'smoke_direction':(-ax).tolist(),'stop':'Šeškinės poliklinika','route':'3G'}
# Bare deciduous trees from mapped nodes, plus documented center tree bays.
tree_points=[np.array(n0['xy']) for n0 in osm['nodes'] if n0['tags'].get('natural')=='tree' and B.buffer(-1).contains(Point(n0['xy']))]
tree_points=[px(*p) for p in [(295,283),(341,269),(316,309),(228,337),(227,378),(425,186),(477,172),(512,185),(671,369),(711,364),(791,410),(816,414),(847,417),(421,515),(436,545),(386,542),(394,576),(455,584),(290,581),(338,654),(386,664),(461,664),(922,497),(936,580),(928,633),(725,21),(1019,163),(1061,207),(1085,359),(1144,444)]]+sorted(tree_points,key=lambda p:np.linalg.norm(p-px(520,440)))
tree_locations=[];hard=unary_union([struct.buffer(.8),market_shape.buffer(2.2),road_union.buffer(.7),parking_union,holes.buffer(.5),garden,ramp_line.buffer(2),deck])
# Allow central grass bays even where broad paved trace overlaps the tree.
for pp in tree_points:
 if hard.contains(Point(pp)) or any(np.linalg.norm(pp-e)<3.2 for e in tree_locations):continue
 if len(tree_locations)>=135:break
 tree_locations.append(pp)
evergreens=[]
for pp in tree_locations:
 z0=height(*pp);base0=p3(pp,z0);lidartop=float(sample(dsm,[pp[0]],[pp[1]],.5)[0])-BASE;h0=min(12.5,max(5.2,lidartop-z0 if lidartop-z0>3 else rng.uniform(6,10)))
 if min(np.linalg.norm(pp-px(*q)) for q in [(671,369),(711,364)])<2.0:
  evergreens.append(pp);h0=max(6.7,h0);rr=h0*.021
  rod(base0,base0+[0,h0,0],rr,'bark','trees','Spruce trunk',7,.026)
  # Irregular layered branches with tapered low-poly needles in several muted tones.
  for j in range(10):
   y1=h0*(.19+j*.073);radius=h0*.30*(1-j/11)
   for k in range(8):
    th=math.tau*(k/8)+rng.uniform(-.16,.16);dr=np.array([math.cos(th),0,math.sin(th)]);lat=np.cross(dr,[0,1,0])
    tip=base0+[0,y1-.35,0]+dr*radius*rng.uniform(.85,1.13)
    root=base0+[0,y1+.22,0];L=radius*.29;cen=root*.40+tip*.60
    vv=[root,cen+lat*L,tip,cen-lat*L,cen+[0,.48,0]]
    batch(['needleDark','needleGreen','needleLight'][(j+k)%3],'trees','Evergreen branch clusters',vv,[0,1,4,1,2,4,2,3,4,3,0,4,0,3,2,0,2,1])
  obstacle(Point(pp).buffer(rr),'tree trunk',z0,z0+h0);continue
 stem=base0+[rng.uniform(-.18,.18),h0*.8,rng.uniform(-.18,.18)];rr=h0*.027
 rod(base0,stem,rr,'bark','trees','Bare deciduous trunks',7,rr*.21)
 for j in range(6):
  ang=j*math.tau/6+rng.uniform(-.6,.6);d0=np.array([math.cos(ang),0,math.sin(ang)]);A=base0+[0,h0*rng.uniform(.36,.70),0];E=base0+d0*h0*rng.uniform(.2,.37)+[0,h0*rng.uniform(.77,.98),0];mid=A*.44+E*.56+[0,-.3,0]
  rod(A,mid,rr*.41,'bark','trees','Main branches',5,rr*.22);rod(mid,E,rr*.22,'twig','trees','Branch tips',4,rr*.035)
  for k in range(2):
   ang2=ang+rng.uniform(-1.5,1.5);F=mid+np.array([math.cos(ang2)*h0*.19,h0*rng.uniform(.13,.25),math.sin(ang2)*h0*.19])
   rod(mid,F,rr*.12,'twig','trees','Fine twigs',4,.009)
 # irregular dark soil planting disk at base. Ground color stays winter-brown.
 if pave_union.contains(Point(pp)):
  q=Point(pp).buffer(.72,quad_segs=5).intersection(pave_union);surf('Tree planting pit','soil',q,lambda x,y:height(x,y)+.19)
 obstacle(Point(pp).buffer(rr),'tree trunk',z0,z0+h0)
# Scattered slushy snow piles and small wet reflective puddles. No broad winter snow cover.
openhard=unary_union([struct.buffer(.35),holes.buffer(.4),ramp_line.buffer(2),garden,deck])
def blob(pp,rx,rz,rise,cat,offset=0):
 z0=height(*pp);center=p3(pp,z0+offset+rise);vs=[center];k=10
 for i in range(k):
  a=i*math.tau/k;r=rng.uniform(.74,1.17);q=pp+np.array([math.cos(a)*rx*r,math.sin(a)*rz*r]);vs.append(p3(q,height(*q)+offset+rng.uniform(0,.05)))
 batch(cat,None,'Small snow piles' if cat=='snow' else 'Wet puddles',vs,[j for i in range(k) for j in (0,1+i,1+(i+1)%k)])
snowcount=0;puddlecount=0
for j in range(300):
 pp=px(rng.uniform(115,1110),rng.uniform(120,725));p0=Point(pp)
 if not B.buffer(-4).contains(p0) or openhard.contains(p0):continue
 if (road_union.distance(p0)<2.1 and not road_union.contains(p0) and not parking_union.contains(p0)) or (tree_locations and min(np.linalg.norm(pp-e) for e in tree_locations)<2.4):
  if snowcount<38:blob(pp,rng.uniform(.45,1.4),rng.uniform(.28,.65),rng.uniform(.08,.22),'snow',.10);snowcount+=1
 if (pave_union.contains(p0) or parking_union.contains(p0)) and puddlecount<40:
  blob(pp,rng.uniform(.35,1.2),rng.uniform(.25,.68),.018,'puddle',.18 if pave_union.contains(p0) else .105);puddlecount+=1
for p0 in [(512,365),(602,381),(608,404),(634,395),(580,446),(562,449),(480,411),(462,382),(685,392),(716,400),(577,623),(585,674),(767,387),(844,357),(286,410),(411,413)]:
 pp=px(*p0);pt=Point(pp)
 if pave_union.contains(pt) and not openhard.contains(pt):
  blob(pp,rng.uniform(.65,1.65),rng.uniform(.32,.85),.015,'puddle',.18);puddlecount+=1
detail_meta['environment']={'bare_trees':len(tree_locations)-len(evergreens),'evergreens':len(evergreens),'snow_piles':snowcount,'puddles':puddlecount,'palette':'December reference photos; damp brick, muted vegetation, overcast'}
for (cat,group,name),(v,i) in detail_batches.items():mesh(name,cat,v,i,group)
# Generate seamless original surface maps, no Google imagery or private photos embedded.
texture_specs={'salmonRender':[3,3,'wall'],'squarePaving':[2.4,2.4,'horizontal'],'squareBand':[.9,.9,'horizontal'],'leafLitter':[2.5,2.5,'horizontal'],'towerRed':[3,3,'wall'],'stairRiser':[2.4,2.4,'wall'],'portalConcrete':[3,3,'wall'],'portalCap':[3,3,'auto'],'panelWall':[3.0,2.75,'wall'],'balconyPattern':[2.0,.72,'wall'],'brick':[2.0,1.05,'wall'],'brickDark':[2.0,1.05,'wall'],'concrete':[3.0,3.0,'auto'],'ground':[7,7,'horizontal'],'road':[5,5,'horizontal'],'parking':[5,5,'horizontal'],'pave':[3.0,3.0,'horizontal'],'cycle':[5,5,'horizontal'],'tile':[2.4,2.4,'wall'],'tunnelWall':[2.4,2.4,'wall'],'tunnel':[2.4,2.4,'horizontal'],'stairs':[2.4,2.4,'horizontal'],'roofDark':[4,4,'horizontal'],'soil':[4,4,'horizontal'],'grass':[4,4,'horizontal'],'canopy':[3,3,'horizontal'],'glass2':[2,3,'wall']}
textures={};Path('output/textures').mkdir(exist_ok=True)
nr=np.random.default_rng(42)
for cat,(sx,sy,mode0) in texture_specs.items():
 N=192;c0=np.array([int(COL[cat][j:j+2],16) for j in (1,3,5)],dtype=float);baseim=np.zeros((N,N,3),float)+c0
 noise=nr.normal(0,1,(N,N));lo=ndi.gaussian_filter(noise,7,mode='wrap');hi=ndi.gaussian_filter(noise,.65,mode='wrap');baseim+=((hi*7)+(lo*75))[...,None]
 im0=Image.fromarray(np.uint8(np.clip(baseim,0,255)));draw=ImageDraw.Draw(im0)
 if cat=='panelWall':
  for j in range(1000):
   x0,y0=nr.integers(0,N,2);c=tuple(np.clip(c0+nr.normal(0,12),0,255).astype(int));draw.point((int(x0),int(y0)),fill=c)
 elif cat=='balconyPattern':
  for x0 in range(-10,N,16):
   for y0 in range(-10,N,32):
    draw.polygon([(x0,y0+16),(x0+8,y0),(x0+16,y0+16),(x0+8,y0+32)],outline='#b7ad9c')
 elif cat in ('brick','brickDark'):
  rows=15;cols=8
  for row in range(rows):
   yy=round(row*N/rows);ye=round((row+1)*N/rows);off=N/cols/2*(row%2)
   draw.line([(0,yy),(N,yy)],fill=(120,107,94),width=1)
   for i in range(-1,cols+1):
    xx=round(i*N/cols+off)
    draw.line([(xx,yy),(xx,ye)],fill=(120,107,94),width=1)
 elif cat=='squarePaving':
  # Slab-level colour drift, subtle fractured joints and fine dirt speckle.
  for row in range(4):
   for j in range(4):
    x0=j*N//4;y0=row*N//4;x1=(j+1)*N//4;y1=(row+1)*N//4
    rgb=tuple(np.clip(c0+nr.normal(0,6),0,255).astype(int))
    draw.rectangle((x0,y0,x1,y1),fill=rgb,outline=tuple(np.clip(c0-25,0,255).astype(int)),width=1)
    for k in range(100):
     xx=int(nr.integers(x0,max(x1,x0+1)));yy=int(nr.integers(y0,max(y1,y0+1)));draw.point((xx,yy),fill=tuple(np.clip(np.array(rgb)+nr.normal(0,16),0,255).astype(int)))
    if (j+row*3)%7==0:
     draw.line([(x0+2,y0+15),(x0+15,y0+20),(x0+24,y0+38),(x1-3,y1-2)],fill=tuple(np.clip(c0-30,0,255).astype(int)),width=1)
 elif cat=='squareBand':
  for j in range(9):
   x0=j*N//9;draw.line([(x0,0),(x0,N)],fill='#525456',width=2);draw.line([(0,x0),(N,x0)],fill='#525456',width=2)
 elif cat=='leafLitter':
  for k in range(1400):
   x0,y0=nr.integers(0,N,2);cc=tuple(np.clip(c0+nr.normal(0,21),0,255).astype(int));draw.ellipse((int(x0),int(y0),int(x0+3),int(y0+1)),fill=cc)
 elif cat in ('pave','tunnel','stairs','stairRiser','tunnelWall','tile'):
  cols=6 if cat=='pave' else 8;rows=6 if cat=='pave' else 10
  for i in range(cols):draw.line([(round(i*N/cols),0),(round(i*N/cols),N)],fill=tuple(np.maximum(c0-15,0).astype(int)),width=1)
  for i in range(rows):draw.line([(0,round(i*N/rows)),(N,round(i*N/rows))],fill=tuple(np.maximum(c0-18,0).astype(int)),width=1)
 elif cat in ('ground','soil','grass'):
  for j in range(800):
   x0,y0=nr.integers(0,N,2);col=tuple(np.clip(c0+nr.normal(0,14),0,255).astype(int));draw.line([(int(x0),int(y0)),(int(x0+nr.integers(-2,3)),int(y0+nr.integers(1,4)))],fill=col,width=1)
 elif cat=='roofDark':
  for x0 in range(0,N,48):draw.line([(x0,0),(x0,N)],fill='#4c504e',width=1)
 elif cat=='canopy':
  for x0 in range(0,N,64):draw.line([(x0,0),(x0,N)],fill='#b9bdb8',width=1)
 fn=Path('output/textures')/(cat+'.jpg');im0.save(fn,quality=83);textures[cat]=base64.b64encode(fn.read_bytes()).decode()
for cat,(label,bg,fg) in sign_images.items():
 im0=Image.new('RGB',(512,112),bg);d=ImageDraw.Draw(im0);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',48)
 while d.textbbox((0,0),label,font=font)[2]>480:font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',font.size-2)
 box0=d.textbbox((0,0),label,font=font);d.text(((512-box0[2])/2,(112-(box0[3]-box0[1]))/2-box0[1]),label,font=font,fill=fg)
 fn=Path('output/textures')/(cat+'.jpg');im0.save(fn,quality=88);textures[cat]=base64.b64encode(fn.read_bytes()).decode();texture_specs[cat]=[1,1,'wall']
# UV function shared by OBJ and viewer: dominant plane on vertical surfaces.
def mesh_uv(pos,inds,cat):
 if cat not in texture_specs:return np.zeros((len(pos),2),np.float32)
 sx,sy,mode0=texture_specs[cat];norm=np.zeros_like(pos)
 if len(inds):
  a,b,c=inds.T;ns=np.cross(pos[b]-pos[a],pos[c]-pos[a]);np.add.at(norm,a,ns);np.add.at(norm,b,ns);np.add.at(norm,c,ns)
 horizontal=(np.abs(norm[:,1])>=np.maximum(np.abs(norm[:,0]),np.abs(norm[:,2]))) if mode0=='auto' else np.full(len(pos),mode0=='horizontal')
 # Horizontal floor uv and dominant wall axes, meter-scaled repeating tiles.
 U=np.where(horizontal,pos[:,0],np.where(np.abs(norm[:,0])>np.abs(norm[:,2]),pos[:,2],pos[:,0]))/sx
 V=np.where(horizontal,-pos[:,2],pos[:,1])/sy
 return np.stack([U,V],axis=1).astype(np.float32)
