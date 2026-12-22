"""Small-scale street furnishings. Pixel anchors in the public 2024 ortho.
All objects are procedural and the positions are approximate."""
def _street_public():
 COL.update({'crossingBlue':'#245187','crossingInk':'#323c47','roadPaint':'#d7d4c7','poleSteel':'#505653','steelRim':'#97958d','wayRed':'#964132','treeGrate':'#525553'})
 def axis(q):return np.array([q[0],0.,-q[1]])
 def mark(q,u):
  n=np.array([-u[1],u[0]]);p=p3(q,height(*q)+.13);d=axis(u);f=axis(n)
  rod(p-[0,.21,0],p+[0,2.95,0],.047,'steelRim',None,'Crossing sign posts',7)
  p=p+[0,2.67,0]
  cube(p,(.71,.71,.041),'white',None,'Crossing trim',d)
  for sg in (-1,1):
   a=p+f*sg*.026
   cube(a,(.664,.664,.014),'crossingBlue',None,'Pedestrian crossing sign',d)
   a=a+f*sg*.012
   batch('white',None,'Graphic triangle',[a-d*.29-[0,.23,0],a+d*.29-[0,.23,0],a+[0,.266,0]],[0,1,2])
   a+=f*sg*.009
   def sym(x,y):return a+d*x+[0,y,0]
   for A,B0 in [[(0,-.071),(.035,.035)],[(.01,-.018),(-.081,-.043)],[(.03,.024),(.115,-.049)],[(0,-.066),(-.088,-.156)],[(0,-.066),(.084,-.156)]]:
    rod(sym(*A),sym(*B0),.018,'crossingInk',None,'Walking pictogram',5)
   rod(sym(.049,.098),sym(.049,.056),.033,'crossingInk',None,'Walking pictogram',7)
 # Endpoints describe the direction of walking. Keep paint off the car parks.
 count=0;zebra=[]
 for a,b in [((404,109),(430,168)),((212,220),(246,189)),((148,456),(202,458)),((590,702),(595,754)),((908,677),(913,735))]:
  a,b=px(*a),px(*b);v=unit(b-a);u=np.array([-v[1],v[0]])
  c=(a+b)*.5;stripes=[]
  for t in np.arange(-8.,8.5,.92):
   m=c+v*t
   stripes.append(LineString([m-2.06*u,m+2.06*u]).buffer(.45/2,cap_style=2))
  geo=unary_union(stripes).intersection(road_union).difference(parking_union).difference(deck).intersection(B)
  if geo.area<1:continue
  zebra.append(geo.convex_hull.buffer(1.34));count+=1;drape('Zebra across street '+str(count),'roadPaint',geo,.13)
  for mid,sg in ((a,-1),(b,1)):
   m=mid+u*sg*2.7
   if B.contains(Point(m)) and not struct.buffer(.7).contains(Point(m)):mark(m,v)
 # Sample the original street vectors for lane markings, keeping the
 # parking, crosswalks and separate bridge deck free of duplicate paint.
 clipping=unary_union(zebra+[deck,parking_union,holes])
 roadlines=[]
 for f in json.load(open('source/grpk_roads.json'))['features']:
  a=f['attributes'];width=float(a.get('JPLOTIS') or 0)
  if width<10 or a.get('LYGMUO')==1 or a.get('VARDAS') not in ('Ukmergės g.','Šeškinės g.'):continue
  for pp in f['geometry']['paths']:
   ln=LineString(pp).intersection(B)
   if ln.is_empty or ln.length<3:continue
   for distance in ([-width/6,width/6] if a.get('VARDAS')=='Ukmergės g.' else [-3.45,0.,3.45]):
    for start in np.arange(1.,ln.length-1,8.0):
     a0,b0=[np.array(ln.interpolate(d).coords[0]) for d in (start,min(start+3.1,ln.length))]
     n=unit(b0-a0);off=distance*np.array([-n[1],n[0]])
     path0=LineString([a0+off,b0+off]).buffer(.061,cap_style=2).intersection(road_union).difference(clipping)
     if path0.area>.02:roadlines.append(path0)
 # Individual draped strips follow changes in elevation on steep sections.
 for i,strip in enumerate(roadlines):drape('Road dash '+str(i),'lane',strip,.115)
 # Single curved neck lamps on the ring road and over the parking.
 poles=0
 for x,y,dx,dy in [(349,132,1,2),(469,107,0,1),(612,96,0,1),(743,85,0,1),(256,238,-1,-1),(210,323,-1,0),(152,405,1,0),(218,537,-1,1),(245,661,1,-1),(351,733,1,-2),(478,756,0,-1),(639,753,0,-1),(821,734,0,-1),(976,723,0,-1),(1041,661,-1,0),(916,289,1,0),(953,395,1,0),(1006,548,1,0),(1064,675,1,0),(1118,579,-1,0),(1070,431,-1,0),(1027,303,-1,0),(841,463,1,0),(872,579,-1,0),(780,669,0,-1),(926,629,-1,0),(776,417,0,1),(419,606,0,1)]:
  q=px(x,y);hd=Point(q)
  if road_union.distance(hd)<.50:
   # Ortho anchors can fall inside the wider GRPK carriageway.
   q0=q.copy();back=unit(np.array([-dx,dy]))
   for shift in np.arange(.25,7.26,.25):
    q=q0+back*shift;hd=Point(q)
    if road_union.distance(hd)>.56:break
   if road_union.distance(hd)<.5:continue
  if not B.buffer(-2).contains(hd) or any(sh.distance(hd)<.55 for sh in [struct,holes,deck,ramp_line]) or any(np.linalg.norm(e-q)<1.9 for e in tree_locations):continue
  if any(k['id'].lower().startswith('parked') and Polygon(k['poly'][0]).distance(Point(local(q)))<.49 for k in obstacles):continue
  p=p3(q,height(*q)+.06);d=unit(np.array([dx,0.,dy]));h=8.4 if x>900 else 7.0
  poles+=1
  rod(p-[0,.13,0],p+[0,h,0],.109,'poleSteel',None,'Galvanized lamp poles',8,.061)
  rod(p,p+[0,.47,0],.138,'darkMetal',None,'Lamp sockets',8,.12)
  last=p+[0,h,0]
  for angle in np.linspace(.25,math.pi/2,6):
   nextp=p+[0,h+.84*math.sin(angle),0]+.84*d*(1-math.cos(angle))
   rod(last,nextp,.056,'poleSteel',None,'Bent lamp arms',6);last=nextp
  rod(last,last+d*.83,.052,'poleSteel',None,'Bent lamp arms',6)
  cube(last+d*.96,(.83,.136,.325),'poleSteel',None,'Road luminaires',d)
  cube(last+d*.96-[0,.078,0],(.67,.043,.266),'light',None,'Road luminaire lenses',d)
 # Planting bed near the old spruce pair.
 drape('Ground under spruce trees','grass',spruce_bed,.176)
 edge=spruce_bed.boundary.buffer(.115,join_style=2)
 prism('Spruce planter edge',edge,lambda x,y:height(x,y)+.03,lambda x,y:height(x,y)+.26,None,'curb','portalCap')
 for pp in tree_locations:
  if not pave_union.contains(Point(pp)) or garden.contains(Point(pp)) or spruce_bed.contains(Point(pp)):continue
  if not (np.linalg.norm(pp-px(565,392))<106):continue
  base=p3(pp,height(*pp)+.204)
  for j in range(13):
   x=(j-6)*.116;cut=.29 if abs(x)<.31 else 0
   for z in (-1,1):
    cube(base+[x,0,z*(.73+cut)*.5],(.081,.022,.73-cut),'treeGrate',None,'Iron tree grilles')
  for k in (-1,1):
   cube(base+[.76*k,0,0],(.055,.058,1.56),'darkMetal',None,'Iron tree surrounds')
   cube(base+[0,0,.76*k],(1.47,.058,.055),'darkMetal',None,'Iron tree surrounds')
 # Low two-armed square lamps on the pedestrian passages.
 for xy in [(312,414),(461,404),(565,310),(594,467),(578,595),(738,404),(823,379),(878,418)]:
  q=px(*xy);a=Point(q)
  if not pave_union.contains(a) or struct.distance(a)<1.5 or holes.distance(a)<1.6 or min(np.linalg.norm(q-e) for e in tree_locations)<2:continue
  base=p3(q,height(*q)+.06)
  rod(base,base+[0,3.8,0],.084,'poleSteel',None,'Pedestrian lamp posts',8,.058)
  rod(base,base+[0,.42,0],.156,'darkMetal',None,'Pedestrian lamp posts',8,.114)
  for k in (-1,1):
   top=base+[k*.56,4.14,0];rod(base+[0,3.28,0],top,.045,'darkMetal',None,'Lamp brackets',6)
   rod(top,top+[0,.29,0],.12,'light',None,'Opal diffusers',8,.209)
   rod(top+[0,.28,0],top+[0,.38,0],.232,'poleSteel',None,'Street lamp caps',8,.078)
  poles+=1
 # Retail directory by the east approach to the square.
 q=px(656,392)
 if struct.distance(Point(q))>1.3:
  p=p3(q,height(*q)+.12);u=unit(np.array([.08,1.]));n=np.array([u[1],-u[0]]);ax=axis(u)
  cube(p+[0,1.52,0],(1.32,3.12,.34),'wayRed',None,'Red plaza directory',ax)
  cube(p+[0,.15,0],(1.46,.32,.50),'plinth',None,'Directory base',ax)
  for k,(label,bg) in enumerate([('ŠEŠKINĖ','#773124'),('IKI','#469549'),('VAISTINĖ','#93733a'),('GĖLĖS','#854245'),('Drogas','#338a9e')]):
   y=p[1]+2.65-.418*k
   for sg in (-1,1):sign_face(q+n*.18*sg,u,n*sg,y,y+.31,1.18,label,bg,'#f1eada',None)
  obstacle(LineString([q-.65*u,q+.65*u]).buffer(.18,cap_style=2),'Square directory',p[1],p[1]+3.12)
 detail_meta['street_furniture']={'crossings':count,'lights':poles,'reference':'2024 orthophoto and street-level observations, approximate positions'}
_street_public()
