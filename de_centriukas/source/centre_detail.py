"""Street-level elevations registered to the existing plan. Heights in metres.
The materials and the lettering are original drawings. Strip facades are created
on the measured footprint, with local sill levels derived from the street side.
"""
COL.update({'ochrePanels':'#b96547','clayTile':'#9f4b39','ochreRed':'#944437','brickReveal':'#6a342a',
 'creamAlu':'#d7d2c6','linen':'#d3b498','wine':'#702e2b','shopBlack':'#26262b','soffit':'#3e4141',
 'shopGrey':'#777573','pharmacy':'#c35133','blueGlass':'#677b84','smokeGlass':'#536263','greyGlass':'#829297',
 'planterRim':'#958d80','lightMetal':'#c8cbca','paleYellow':'#edc556','bronze':'#876d57',
 'caps':'#553e37','quartz':'#ded4bf','rust':'#8c392b','terracotta':'#b4604c','blueSteel':'#33404c'})
def paint_shop_sign(label,bg,fg):
 # Original lettering approximations with a consistent stroke weight at street scale.
 logo=label in ('iki','X','MAXIMA')
 w,h=((384,320) if label in ('iki','X') else (640,142))
 im=Image.new('RGB',(w,h),bg); d=ImageDraw.Draw(im)
 style='DejaVuSans-BoldOblique.ttf' if logo else 'DejaVuSansCondensed-Bold.ttf'
 def font(sz):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/'+style,sz)
 ft=font(int(h*(.90 if logo else .69)));box=d.textbbox((0,0),label,font=ft)
 factor=min((w*.90)/(box[2]-box[0]),(h*(.67 if label=='iki' else .80))/(box[3]-box[1]))
 ft=font(max(12,round(ft.size*factor)));bb0=d.textbbox((0,0),label,font=ft)
 x=(w-bb0[2]-bb0[0])/2;y=(h-bb0[3]-bb0[1])/2
 if label=='iki':
  d.text((x,y-19),label,font=ft,fill=fg);d.polygon([(90,273),(280,266),(190,307)],fill='#ecbf3a')
 elif label=='MAXIMA':
  for j,c1 in enumerate(label):
   t=x+ft.getlength(label[:j]);d.text((t,y),c1,font=ft,fill='#bc3536' if c1=='X' else fg,stroke_width=3,stroke_fill='#eae6d9')
 elif label=='X':
  d.text((x,y),label,font=ft,fill=fg)
 else:
  d.text((x,y),label,font=ft,fill=fg)
  if label in ('FOTOGRAFIJA','Drogas','GAUSA','Eurovaistinė','CAMELIA'):
   d.line([(15,h-12),(w-15,h-12)],fill=fg,width=3)
 return im
def _ax2(v):return np.array([v[0],0.,-v[1]])
class StreetFace:
 def __init__(self,id,a,b,n):
  self.id=id; self.n=n; self.L=L=float(np.linalg.norm(b-a));self.u=unit(b-a)
  if np.dot(self.u,[-n[1],n[0]])<0:self.u=-self.u;a,b=b,a
  self.a=a;self.b=b;self.axis=_ax2(self.u)
  self.ground=float(np.median([height(*(a+(b-a)*t+n*.6)) for t in [.14,.39,.61,.86]]))+.14
 def pt(self,x,d):return self.a+self.u*x+self.n*d
 def panel(self,x1,x2,lo,hi,d,th,cat):
  if hi-lo<.005 or x2-x1<.005:return
  panel(self.pt(x1,d),self.pt(x2,d),self.ground+lo,self.ground+hi,cat,self.id,'Street front '+self.id,th)
 def cube(self,x,wy,w,h,d,dep,cat):
  cube(p3(self.pt(x,d),self.ground+wy),(w,h,dep),cat,self.id,'Street front '+self.id,self.axis)
 def rod(self,x1,z1,d1,x2,z2,d2,rad,cat='metal'):
  rod(p3(self.pt(x1,d1),self.ground+z1),p3(self.pt(x2,d2),self.ground+z2),rad,cat,self.id,'Street hardware',5)
 def glass(self,x,w,lo,hi,d=.16,panes=2,frame='creamAlu',tone='smokeGlass',transom=True):
  if w<.28 or hi-lo<.45:return
  self.cube(x,(lo+hi)/2,w+.11,hi-lo+.11,d-.045,.10,frame)
  self.cube(x,(lo+hi)/2,w,hi-lo,d+.016,.041,tone)
  for j in range(1,panes):
   self.cube(x+w*(j/panes-.5),(hi+lo)/2,.048,hi-lo,d+.055,.038,frame)
  if transom:self.cube(x,hi-.38,w,.05,d+.053,.04,frame)
  self.cube(x,lo-.075,w+.17,.075,d+.061,.21,frame)
 def sign(self,x,w,bot,h,d,text,bg,fg='#f2eee4'):
  self.cube(x,bot+h*.5,w+.08,h+.07,d-.08,.15,'soffit')
  sign_face(self.pt(x,d+.012),self.u,self.n,self.ground+bot,self.ground+bot+h,w,text,bg,fg,self.id)
 def stairs(self,x,w,count=3,rise=.145,depth=.32,mat='clayTile',off=.1):
  for j in range(count):
   out=off+(count-j)*depth
   self.cube(x,(j+1)*rise-.14,w+(count-j)*.12,.28,(out+off)/2,out-off,mat)
   self.cube(x,(j+1)*rise-.013,w+(count-j)*.12,.031,out,.055,'planterRim')
 def trim(self,h,material='brick'):
  self.panel(0,self.L,-.75,.28,.05,.12,'plinth')
  self.panel(0,self.L,h-.16,h-.03,.048,.15,material)
  self.panel(-.025,self.L+.025,h-.042,h+.045,.045,.24,'caps')
 def portico(self,x,w,h,top=1.6):
  self.cube(x,h*.5,w,h,.14,.27,'salmonRender')
  self.cube(x,h*.5-.17,w-.60,h-.34,.30,.15,'brickReveal')
  self.glass(x,w-.94,.27,2.52,.40,2,'creamAlu','smokeGlass')
  self.glass(x,w-1.10,3.54,h-.68,.39,2,'creamAlu','greyGlass',False)
  self.cube(x,h+.035,w+.12,.14,.16,top,'metal')
  self.stairs(x,w-.69,2,.126,off=.4)
  for j in [-1,1]:
   self.cube(x+j*(w/2-.14),h*.5,.32,h,.4,.79,'salmonRender')
  obstacle(LineString([self.pt(x-w/2,.32),self.pt(x+w/2,.32)]).buffer(.31,cap_style=2),'Facade projection '+self.id)
 def awning(self,x,w):
  z=self.ground;lm=x-w/2;rm=x+w/2
  for i in range(7):
   s=lm+w*i/7;e=s+w/7
   mat='linen' if i%2 else 'awningCanvas'
   batch(mat,self.id,'Folded courtyard awnings',[p3(self.pt(xx,d),z+y) for xx,d,y in [(s,.2,3.22),(e,.2,3.22),(e,2.36,2.34),(s,2.36,2.34)]],[0,1,2,0,2,3])
   self.panel(s,e,2.17,2.34,2.36,.06,mat)
  for xx in [lm+.08,rm-.08]:
   self.rod(xx,3.20,.24,xx,2.29,2.33,.047,'wine')
   self.rod(xx,2.31,2.28,xx,-.12,2.28,.046,'wine')
   self.panel(xx-.05,xx+.05,.08,.91,1.3,1.92,'shopBlack')
  self.cube(x,.48,w,.82,2.28,.09,'shopBlack')
  self.cube(x,.50,w-.22,.57,2.34,.04,'wine')
  self.cube(x,.94,w+.01,.074,2.29,.17,'caps')
  for xx in np.linspace(lm+.15,rm-.15,5):self.cube(xx,.51,.063,.87,2.365,.04,'darkMetal')
  obstacle(Polygon([self.pt(xx,zz) for xx,zz in [(lm,0),(rm,0),(rm,2.33),(lm,2.33)]]),'Cafe veranda')
def street_frontage(r,a,b,n):
 id=r['id'];L=np.linalg.norm(a-b);mid=(a+b)/2
 ix=(mid[0]-cx)*1226/W+613;iy=(cy-mid[1])*838/H+419
 store=id=='B108319006';photo=id=='B667418896';cafe=id=='B107365607'
 if id not in ('B108319006','B667418896','B107365607','B62380614','B108352965','B15875866','B62293691','B107365618'):return False
 if L<3.1:return False
 s=StreetFace(id,a,b,n);h=r['roof_abs_m']-BASE-s.ground
 panel0=s.panel;tile='clayTile';deep='brickReveal';light='creamAlu'
 if cafe and L>40 and n[1]<-.6:
  # Ascending blank ends and projecting, full-height red portal bays alternate
  # with the twin cream canopies of the restaurant.
  s.trim(h,'salmonRender');panel0(0,L,.16,h-.08,.04,.09,'salmonRender')
  for j in range(16):
   x=L*(j+.5)/16
   if min(abs(x-L*f) for f in [.36,.625,.894])<2.10:continue
   localH=height(*s.pt(x,.92))+.14-s.ground
   s.glass(x,1.95,.68+localH,2.22+localH,.14,2,'creamAlu','smokeGlass')
   s.glass(x,1.88,3.69,5.25,.14,2,'creamAlu','greyGlass' if j%4 else 'window',False)
  for frac in [.36,.625,.894]:s.portico(L*frac,3.42,h+1.18,2.35)
  s.cube(L*.62,3.14,L*.54,.24,.14,.43,'redAccent')
  for frac in [.495,.757]:s.awning(L*frac,L*.196)
  s.sign(L*.625,3.03,2.48,.65,.81,'BROLIŲ UŽEIGA','#342e2c')
  s.sign(L*.894,2.86,2.54,.59,.79,'LOMBARDAS','#23365b')
  s.sign(L*.895,2.63,h-.19,1.02,.52,'24 / 7','#31303b')
  r['facade']='Twin canopy restaurant, three tall portals and salmon-render piers, hand-modelled from plaza views.'
  return True
 if photo and n[0]>.51 and n[1]<-.4 and 476<ix<518 and iy>315:
  # Six bays of the photographic studio span two collinear pieces of plan.
  s.trim(h);elev=176.58-BASE-s.ground
  panel0(0,L,h-.18,elev,.01,.33,'brick')
  panel0(0,L,elev-.067,elev+.03,.02,.51,'soffit')
  count=max(1,round(L/3.03))
  for j in range(count):
   c=L*(j+.5)/count;w=L/count-.67
   s.glass(c,w,3.83,elev-.73,.19,2,light,'greyGlass' if j%2==0 else 'smokeGlass',False)
   s.glass(c,w,.58,2.99,.18,2 if j==0 else 1,light,'shopBlack' if j==0 else 'wine')
   if j and L>9:
    s.sign(c,w-.19,.76,.64,.34,'FOTOGRAFIJA' if j==1 else 'GĖLĖS','#59423b' if j==1 else '#643236')
   s.cube(c-w/2-.26,3.62,.45,7.19,.26,.45,'brick')
  s.cube(L/2,3.36,L,.52,.32,.69,'ochreRed')
  if L>9:
   s.sign(L*.39,4.0,3.10,.55,.72,'FOTOGRAFIJA','#e1dfd3','#252b35')
   s.sign(L*.83,2.88,3.10,.55,.72,'GĖLĖS','#69232c')
   s.stairs(1.48,2.5,4,.136,.33,'warmStone',.27)
  r['facade']='Brick studio, six upper bays and deep shopfront fascia, adjusted from observed upper LiDAR tier.'
  return True
 if photo and L>30 and n[1]<-.9:
  s.trim(h)
  for j in range(11):
   x=L*(j+.5)/11;lo=height(*s.pt(x,.82))+.17-s.ground
   s.glass(x,L/11-.47,lo+.36,lo+2.55,.09,2,light,'glass2')
   s.cube(x,lo+.66,L/11-.53,.50,.23,.04,'paleYellow')
  s.cube(L/2,2.74,L,.16,.34,.73,'warmStone')
  s.sign(L*.65,7.1,2.80,.96,.46,'VAISTINĖ','#efc74b','#a2312f')
  s.stairs(L*.65,4.58,3,.13,.33,'warmStone')
  return True
 if photo and n[0]>.5 and n[1]>.6 and L>5:
  s.trim(h);k=max(2,round(L/3.75))
  for j in range(k):
   x=(j+.5)*L/k;gg=height(*s.pt(x,.75))+.18-s.ground
   if h-gg>1.45:s.glass(x,1.86,gg+.48,min(h-.24,gg+2.15),.13,2,light,'glass2',False)
  return True
 if store and ix>365 and iy<604 and (n[1]>.7 or n[0]>.7) and not (n[1]>.5 and iy>475 and ix<497):
  s.trim(h);cornice=176.7-BASE-s.ground
  islong=iy<440 and L>28
  snack=iy<435 and ix>490 and L>5.5
  drug=iy>462 and iy<545 and n[0]>.53
  second=iy<482 and L>=4.2
  if second:
   panel0(0,L,h-.06,cornice,.01,.23,'brick');panel0(0,L,cornice-.07,cornice+.02,.08,.28,'soffit')
  k=max(2,round(L/3.45))
  for j in range(k):
   x=(j+.5)*L/k;ww=min(2.71,L/k-.56);gg=height(*s.pt(x,.86))+.13-s.ground
   s.glass(x,ww,.49+gg,2.72+gg,.12,2,'frame','glass2' if j%3 else 'smokeGlass')
   if second:s.glass(x,ww*.83,4.1,cornice-1.05,.17,2,light,'greyGlass' if j%3 else 'blueGlass',False)
   if drug:s.cube(x,.90+gg,ww-.04,.63,.24,.058,'shopGrey')
  s.cube(L*.50,3.13,L,.42,.25,.56,'shopGrey' if drug else 'brickDark')
  if drug and L>8:
   s.sign(L*.56,min(L*.75,6.42),2.72,.93,.58,'Drogas','#338a9e')
   s.cube(L*.56,3.78,min(7.5,L*.81),.14,.36,.91,'lightMetal')
  if snack:
   s.cube(L/2,3.63,L+.5,1.39,.90,1.96,'shopBlack')
   s.sign(L/2,L*.90,3.29,.89,1.92,'SHAKEsnack','#26222b','#f4e3d3')
   for k0 in [.31,L-.31]:s.cube(k0,1.46,.36,3.1,1.59,.48,'brick')
   for x in (.31,L-.31):obstacle(Point(s.pt(x,1.59)).buffer(.23,cap_style=3),'Shopfront pier')
  if islong:
   s.sign(L*.82,4.92,2.75,.69,.60,'VAISTINĖ','#e8e4de','#467a56')
   s.cube(L*.59,2.67,4.85,.13,.86,1.67,'darkMetal')
   s.cube(L*.59,.99,4.03,.12,.43,.84,'shopGrey')
   for i in (-1,1):s.rod(L*.59+i*1.95,2.03,.26,L*.59+i*1.95,2.62,1.59,.033,'shopBlack')
  if 8.5<L<12 and 453<iy<475:
   # Closed external steel stair, with top landing and inclined rails.
   s.cube(L*.63,3.66,2.65,.18,1.04,2.0,'concrete')
   s.glass(L*.64,1.75,3.79,6.06,.31,2,light,'window')
   for x in (L*.63-1.02,L*.63+1.02):s.rod(x,0,1.8,x,3.75,1.8,.072)
   for j in range(18):s.cube(.8+j*.278,.19+j*.195, .298,.087,1.18,1.23,'metal')
   for depth in (.58,1.78):
    for up in (0.,1.02):s.rod(.68,.1+up,depth,5.77,3.67+up,depth,.051)
    for k0 in range(0,19,3):s.rod(.68+k0*.28,.1+k0*.196,depth,.68+k0*.28,1.12+k0*.196,depth,.023)
   obstacle(Polygon([s.pt(x,z0) for x,z0 in [(.65,.53),(5.8,.53),(5.8,1.87),(.65,1.87)]]),'Steel stair profile')
  r['facade']='Two-tier brick shops, glazed street displays, awnings and galvanised external stair, local heights from LiDAR and panoramas.'
  return True
 if id in ('B62380614','B108352965','B15875866','B62293691','B107365618'):
  s.trim(h)
  if id=='B15875866':
   panel0(0,L,.12,h-.10,.04,.12,'brick')
   for j in range(max(1,round(L/2.7))):
    x=L*(j+.5)/max(1,round(L/2.7))
    for k in range(2):
     if 3.19*k+2.66<h:s.glass(x,1.1,.94+3.19*k,2.69+3.19*k,.115,1,'bronze','smokeGlass',False)
   r['facade']='Red masonry, narrow punched windows. Distinct upper tiers based on LiDAR.'
  elif id=='B108352965' or id=='B62293691':
   isrest=id=='B62293691';s.trim(h,'ochrePanels')
   x1=0
   if isrest:
    panel0(0,L,.14,h-.18,.09,.19,'warmStone')
    s.cube(L/2,h-.35,L,.48,.32,.78,'shopBand')
   k=max(1,round(L/3.6))
   for j in range(k):
    x=L*(j+.5)/k;width=L/k
    for level in range(2 if isrest else 3):
     if isrest:
      s.glass(x,width*.79,.42+level*3.2,2.9+level*3.2,.22,2,'shopBand','smokeGlass',False)
     elif level==0 or (n[1]>.8 and x>L*.56):
      s.glass(x,width-.10,.31+level*3.24,3.44+level*3.24,.15,2,'metal','greyGlass',False)
     else:s.glass(x,width-.70,.81+level*3.24,2.95+level*3.24,.13,2,'frame','blueGlass',False)
   if isrest and L>32 and n[1]<-.9:s.sign(L*.31,6.58,2.70,.77,.35,'AGOTOS GRYČIA','#362927','#e5d6b7')
   r['facade']='Warm orange cladding, large glazed bands and inset windows.'
  elif id=='B62380614':
   # Cooler silver and gold reflections in the horizontally divided glass skin.
   lower=min([height(*s.pt(x,.32)) for x in [0,L*.3,L*.66,L]])-s.ground-.11
   panel0(0,L,lower,h-.10,.12,.17,'smokeGlass')
   for k in range(1,max(1,math.ceil((h-lower)/1.20))):
    z=lower+k*1.20
    if z<h:
     panel0(0,L,z-.024,z+.024,.25,.074,'lightMetal')
     if k%4==1:panel0(0,L,z+.028,min(z+1.17,h-.08),.214,.019,'greyGlass')
   for x in np.linspace(0,L,max(3,round(L/2.19)+1)):s.cube(x,(h+lower)/2,.045,h-lower,.26,.065,'metal')
   for xf in ([.21,.84] if n[0]>.7 else [.12]):
    w0=min(2.75,L*.13)
    s.cube(L*xf,h*.5,w0,h,.28,.31,'ochrePanels')
    s.cube(L*xf,h*.68,w0,.22,.46,.05,'redAccent')
   if n[1]<-.85 and L>16:s.sign(L*.67,6.54,h-1.88,1.02,.5,'B-ONE','#43575b')
   r['facade']='Silver reflective curtain wall, layered transoms and terracotta fins.'
  else:
   k=max(1,round(L/3.70))
   for j in range(k):
    x=(j+.5)*L/k
    s.glass(x,L/k-.22,.28,3.74,.19,2,'concrete','glass2',False)
    s.cube(x,2.08,.32,4.1,.31,.52,'creamAlu')
   panel0(0,L,3.94,h,.14,.30,'blueSteel')
   for z in np.arange(4.10,h,.44):panel0(0,L,z,z+.055,.39,.21,'frame')
   if L>25:s.sign(L*.55,6.97,4.54,.94,.61,'OPTIKA','#24343a')
   r['facade']='Contrasting horizontal silver louvers, glass and pale ground-floor piers.'
  return True
 return False
def iki_frontages(r,shape):
 id=r['id'];roof=r['roof_abs_m']-BASE
 r['facade']='Stepped red tile fascia and pharmacy clock, arcade, south display bays, silver louvres and white four-faced IKI totem.'
 for p in polys(shape):
  for aa,bb1 in zip(p.exterior.coords[:-1],p.exterior.coords[1:]):
   aa,bb1=np.array(aa),np.array(bb1);u=unit(bb1-aa);n=np.array([-u[1],u[0]]);mid=(aa+bb1)*.5
   if p.contains(Point(mid+n*.10)):n=-n
   s=StreetFace(id,aa,bb1,n);L=s.L
   if L<2:continue
   ix=(mid[0]-cx)*1226/W+613;iy=(cy-mid[1])*838/H+419
   h=roof-s.ground;s.trim(h,'clayTile')
   if n[0]>.8 and L>33:
    # Main parking front, with an open strip of silver blades above the roof.
    s.ground=12.49
    s.cube(L/2,1.56,L,3.52,.045,.12,'clayTile')
    for j in range(13):
     x=(j+.5)*L/13
     if x>20.3:s.glass(x,L/13-.12,.06,2.77,.16,2,'metal','ikiEntry',True)
    s.panel(.04,L*.52,2.76,6.99,.23,.49,'soffit')
    for i in range(29):
     z=2.84+i*.215
     s.cube(L*.26,z,L*.52,.085,.57,.45,'ikiSilver')
    for x in [.12,L*.26,L*.512]:s.cube(x,5.84,.12,6.20,.388,.16,'metal')
    s.cube(L*.753,5.01,L*.495,3.85,.23,.51,'metal')
    for j in range(10):
     x=L*(.52+.05*j);wd=L*.05-.054
     s.cube(x,4.96,wd,3.34,.53,.27,'ikiSignWhite')
     for z,cat in [(3.73,'ikiGreen'),(4.46,'ikiGreenDark')]:
      s.cube(x,z,wd,.71,.672,.05,cat)
    s.cube(L*.75,3.03,L*.51,.20,.93,2.13,'lightMetal')
    s.cube(L*.75,2.91,L*.51,.065,.93,2.08,'soffit')
    for x in [L*.51,L*.75,L-.12]:s.cube(x,1.42,.19,3.08,1.67,.17,'metal')
    s.sign(L*.755,3.75,3.64,2.65,.84,'iki','#e7e8d9','#54953c')
    s.cube(L*.325,1.83,6.13,3.97,.94,.46,'maximaBlue')
    s.sign(L*.325,5.84,1.96,1.45,1.28,'ADMIRAL','#1d3275','#eff1d9')
    s.glass(L*.325,2.26,.08,1.9,1.23,2,'creamAlu','shopBlack')
    # Four-sided roof cabinet, with the low rail built under it.
    xy=s.pt(L*.238,-2.8);base=roof
    for patch in r['roof_patches']:
     if recshape(patch).covers(Point(xy)):base=max(base,patch['height_abs_m']-BASE)
    base=max(base,s.ground+7.86)
    for dx in [-1.2,1.2]:
     for dz in [-1.2,1.2]:
      cube(p3(xy+s.u*dx+n*dz,(base+roof)/2),(.119,base-roof+.56,.12),'darkMetal',id,'Roof sign uprights',s.axis)
    cube(p3(xy,base+1.50),(3.34,2.87,3.34),'ikiSignWhite',id,'IKI rooftop cabinet',s.axis)
    for normal in (n,-n,s.u,-s.u):
     sign_face(xy+normal*1.67,np.array([-normal[1],normal[0]]),normal,base+.09,base+2.92,3.32,'iki','#e9ede0','#489641',id)
   elif n[0]>.75:
    s.panel(0,L,-.80,h,.035,.16,'clayTile')
    for x in np.arange(1,L-.7,2.3):
     s.cube(x,h*.44,.35,h*.88,.24,.46,'clayTile')
     s.cube(x,-.1,.69,.36,.15,.08,'shopBlack')
    s.cube(L/2,h-.56,L,1.18,.27,.54,'clayTile')
   elif n[1]>.6 or n[0]<-.65:
    corner=(n[0]<-.55 and n[1]>.52 and L>11)
    north=n[1]>.77
    loja=n[0]<-.85 and 544<iy<613
    gausa=n[0]<-.85 and iy>612
    fascia=2.83 if not gausa else 3.64
    s.panel(0,L,fascia,h+.02,.14,.35,'clayTile')
    overhang=1.69 if (corner or north) else .62
    s.cube(L/2,(h+fascia)/2,L,h-fascia,overhang*.51,overhang,'clayTile')
    s.cube(L/2,fascia-.043,L,.085,overhang*.51,overhang,'soffit')
    s.cube(L/2,h+.055,L,.075,overhang*.51,overhang+.04,'caps')
    k=max(1,round(L/(2.14 if gausa else 2.85)))
    for j in range(k):
     x=(j+.5)*L/k;w=L/k
     sill=.29+min(.3,max(-.2,height(*s.pt(x,.92))+.14-s.ground))
     s.glass(x,w-(.61 if gausa or loja else .12),sill,fascia-.12,.16,1 if gausa else 2,'metal' if north or corner else 'darkMetal','glass2' if j%3 else 'smokeGlass',False)
     if gausa or loja or n[0]<-.90:
      s.cube(x-w/2+.11,fascia*.51,.34,fascia,.34,.63,'clayTile')
     if corner or north:
      s.cube(x,sill+.32,w-.07,.60,.253,.057,'pharmacy' if corner else 'ochreRed')
     if north and L>20 and j%2==0:
      s.cube(x,1.56,w-.25,1.44,.25,.056,'warmStone')
      s.cube(x,1.93,w-.4,.51,.30,.047,'creamAlu')
      s.cube(x,1.31,w-.45,.22,.30,.04,'wine' if j%3 else 'needleDark')
    if corner:
     s.sign(L*.53,7.2,3.07,.91,overhang+.07,'Gintarinė vaistinė','#f3e8d5','#ab3c2b')
     s.cube(L*.79,3.53,.81,.29,overhang+.16,.23,'ikiGreen')
     s.cube(L*.79,3.53,.29,.86,overhang+.16,.23,'ikiGreen')
     s.stairs(L*.48,L*.89,2,.119,.32,'clayTile',off=.67)
     s.cube(1.0,1.30,.26,3.09,1.57,.28,'metal')
     s.cube(1.38,3.58,.85,.85,1.83,.16,'creamAlu')
     for i in range(12):
      ang=i*math.pi/6;s.cube(1.38+.327*math.cos(ang),3.58+.327*math.sin(ang),.044,.049,1.919,.028,'darkMetal')
     s.rod(1.38,3.58,1.94,1.19,3.69,1.94,.035,'shopBlack');s.rod(1.38,3.58,1.94,1.44,3.89,1.94,.023,'shopBlack')
    elif n[0]<-.85 and 450<iy<540 and L>15:
     s.sign(L*.48,5.77,2.95,.89,.73,'VIZIJA','#872e36')
     s.cube(L*.48,2.72,7.1,.16,.72,1.41,'ochreRed')
    elif loja:
     s.sign(L*.37,7.73,2.79,1.07,.92,'GAUSA','#725574')
     s.stairs(L*.37,7.15,3,.145,.34,'clayTile',.45)
    elif gausa:
     s.sign(L*.52,5.15,3.85,1.24,.79,'DRABUŽIAI','#725574')
    elif north and L>20:s.stairs(L/2,L-.5,2,.115,.33,'clayTile',.36)
   else:
    s.panel(0,L,.21,h,.062,.15,'clayTile')
    for x in np.arange(.9,L-.7,2.15):s.cube(x,h*.41,.24,h*.84,.20,.26,'brickDark')
def finish_upper_floors():
 for r in records:
  id=r['id']
  if id not in ('B108352965','B15875866','B62293691','B107365618','B62380614'):continue
  for patch in r['roof_patches']:
   shape=recshape(patch);rise=patch['rise_m']
   if shape.area<33 or rise<2.6:continue
   for p in polys(shape.simplify(.49)):
    for av,bv in zip(list(p.exterior.coords)[:-1],list(p.exterior.coords)[1:]):
     a,b=np.array(av),np.array(bv);L=np.linalg.norm(b-a);u=unit(b-a);n=np.array([-u[1],u[0]])
     if L<3.7 or not B.buffer(-.11).contains(Point((a+b)/2)):continue
     if p.contains(Point((a+b)/2+n*.12)):n=-n
     f=StreetFace(id,a,b,n);f.ground=r['roof_abs_m']-BASE
     lvl=max(1,round(rise/3.27));fh=rise/lvl
     if id=='B107365618':
      for j in range(max(1,round(L/1.94))):
       w=L/max(1,round(L/1.94))
       f.cube((j+.5)*w,rise/2,w-.036,rise,.23,.24,['greyGlass','blueSteel','blueGlass','metal'][j%4])
      for j in range(1,lvl):f.cube(L/2,j*fh,L,.055,.39,.066,'metal')
     elif id=='B62380614':
      for k in range(2):f.cube(L/2,k*1.23+.6,L,.055,.13,.12,'lightMetal')
     else:
      count=max(1,round(L/(2.7 if id=='B15875866' else 3.58)))
      for j in range(count):
       x=L*(j+.5)/count
       for k in range(lvl):
        if id=='B15875866':
         f.glass(x,1.15,k*fh+.76,(k+1)*fh-.56,.21,1,'bronze','smokeGlass',False)
        else:
         f.glass(x,L/count-.66,k*fh+.49,(k+1)*fh-.34,.19,2,'lightMetal','greyGlass' if j%3 else 'blueGlass',False)
     f.cube(L/2,rise+.016,L,.075,.09,.26,'metal')
def build_square_tower(center):
 # Two independent red piers, the open metal tree pattern seen through them,
 # two lamp hoods and a lower steel frame. Older closed central core omitted.
 v=np.array([0.,1.,0.]);d=unit(np.array([.78,0.,-.626]));f=np.cross(d,v)
 def pt(x,y,z=0):return center+d*x+v*y+f*z
 def post(x,y,z,w,h,depth,c):cube(pt(x,y,z),(w,h,depth),c,'fountain','Square landmark',d)
 def link(x,y,x1,y1,r=.019,z=0):rod(pt(x,y,z),pt(x1,y1,z),r,'darkMetal','fountain','Open steel tracery',5)
 for s in (-1,1):
  post(s*.636,5.96,0,.51,11.98,.60,'towerRed')
  for k in (-1,1):
   post(s*.636+k*.22,5.98,0,.046,11.91,.65,'towerRib')
   post(s*.636,5.98,k*.31,.31,11.90,.03,'terracotta')
  post(s*.995,11.97,0,1.24,.37,1.07,'towerRed')
  post(s*.995,12.19,0,1.27,.094,1.09,'caps')
  post(s*1.31,11.69,0,.35,.27,.49,'soffit')
  for k in [-1,1]:
   post(s*1.32,11.47,k*.17,.25,.19,.25,'light')
   post(s*1.32,11.54,k*.17,.34,.09,.30,'darkMetal')
  for z0 in [-.35,.35]:
   link(s*.25,2.47,s*.25,3.35,.035,z0);link(s*.88,2.47,s*.88,3.35,.034,z0)
   link(s*.25,2.47,s*.88,2.47,.035,z0);link(s*.25,3.35,s*.88,3.35,.035,z0)
 post(0,11.48,0,.86,1.04,.52,'towerRed')
 post(0,2.83,0,.75,.66,.42,'towerShadow')
 post(0,2.85,.23,.65,.43,.042,'bronze')
 link(0,3.25,0,10.99,.031)
 for j in range(16):
  y=3.25+j*.474
  for sg in (-1,1):
   link(0,y,sg*.388,y+.343,.017)
   link(sg*.19,y+.175,sg*.34,y+.17,.013)
   if j%2:link(sg*.34,y+.17,sg*.34,y+.29,.013)
 link(0,11.92,0,12.49,.018)
