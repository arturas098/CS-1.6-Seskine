"""Stationary, unbranded street vehicles in mapped parking parcels.
Locations and row headings use the existing 2024 ortho. Body types and colours
are a winter street-scene approximation, not identifiable cars from imagery.
"""
def _parked_vehicles():
    # Coordinates on the 1226×838 reference, headings from image south toward east.
    rows = {
        'IKI':[
            (786,474,176,'wagon','pearl'),(818,470,5,'compact','blue'),
            (864,467,-2,'suv','graphite'),
            (784,510,4,'compact','graphite'),(796,509,183,'wagon','silver'),
            (805,508,185,'compact','dust'),(858,503,3,'suv','night'),
            (792,561,183,'wagon','graphite'),(816,557,184,'suv','pearl'),
            (825,557,4,'compact','silver'),(878,553,184,'wagon','night'),
            (819,573,183,'compact','blue'),(806,609,3,'compact','graphite'),
            (816,608,5,'suv','silver'),(858,606,182,'compact','plum'),
            (867,605,183,'wagon','dust'),(876,604,3,'compact','silver'),
            (878,656,3,'compact','graphite'),(911,654,183,'suv','pearl')],
        'Market':[
            (390,618,160,'compact','graphite'),(414,627,164,'compact','silver'),
            (446,632,177,'wagon','silver'),
            (444,667,177,'compact','plum'),(459,668,-4,'compact','graphite')],
        'Maxima':[
            (239,744,56,'compact','pearl'),(230,757,234,'wagon','graphite'),
            (218,775,55,'compact','silver'),(185,764,231,'suv','night')]
    }
    # Keep vehicle shapes out of buildings, roadways, circulation aisles,
    # walkways and props even after a later geometry revision.
    clearways=[]
    for way in osm['ways']:
        tags,pts=way['tags'],way['xy']
        if len(pts)<2 or tags.get('highway') not in ('service','footway','path','pedestrian','cycleway'):continue
        axis=LineString(pts)
        if axis.intersects(B):clearways.append(axis.buffer(2.22 if tags['highway']=='service' else 1.0,cap_style=2))
    nearby=[Polygon([(cx+x,cy-z) for x,z in o['poly'][0]]) for o in obstacles]
    protected=unary_union([struct,road_union,holes,deck,ramp_line.buffer(1.7),market_shape,*nearby,*clearways])
    free_parking=parking_union.buffer(-.04).difference(protected.buffer(.10))
    COL.update({
        'carpearl':'#d6d4ca','carsilver':'#9da6a7','cardust':'#847f75',
        'carnight':'#353b40','cargraphite':'#53595d','carplum':'#833e40','carblue':'#385770',
        'carRubber':'#232526','carChrome':'#c3c4bc','carRed':'#ad3429','carLens':'#e6e2d3',
        'carTrim':'#363b3e','carHub':'#858e92'
    })
    # Overall dimensions, wheelbase, tire radius, cabin start and rear roof end.
    dims={'compact':(4.04,1.77,1.46,2.52,.308,-.87,-.68),
          'suv':(4.40,1.87,1.67,2.65,.352,-.91,-.69),
          'wagon':(4.68,1.84,1.49,2.76,.324,-.94,-.77)}
    def surface(q):
        # Same two triangles and asphalt offset used by the parking drape.
        x=(q[0]-xs[0])*Nx/W;y=(q[1]-ys[0])*Ny/H
        i,j=int(x),int(y);u=x-i;v=y-j
        h00,h10,h01,h11=hs[j,i],hs[j,i+1],hs[j+1,i],hs[j+1,i+1]
        h=h00*(1-u-v)+h10*u+h01*v if u+v<=1 else h11*(u+v-1)+h01*(1-u)+h10*(1-v)
        return float(h)+.075
    placed=[]
    counts={}
    def place(x,y,angle,kind,paint):
        site=px(x,y);phi=math.radians(angle)
        u=np.array([math.sin(phi),-math.cos(phi)]);v=np.array([u[1],-u[0]])
        length,width,roof,wheelbase,r,tail,roof_end=dims[kind];a,b=length/2,width/2
        foot=Polygon([site+u*a*dx+v*b*dz for dx,dz in ((-1,-.82),(-.91,-1),(.89,-1),(1,-.78),(1,.78),(.89,1),(-.91,1),(-1,.82))])
        if not free_parking.covers(foot) or any(foot.distance(other)<.56 for other in placed):
            return False
        # The chassis rests on a plane fitted through the four tire contacts.
        # Each tire then follows its individual sample on uneven asphalt.
        supports=[(s*wheelbase/2,t*(b-.085)) for s in (-1,1) for t in (-1,1)]
        floor=np.array([surface(site+u*i+v*j) for i,j in supports])
        A=np.array([[i,j,1] for i,j in supports])
        slope,rake,base=np.linalg.lstsq(A,floor,rcond=None)[0]
        if max(abs(A@np.array([slope,rake,base])-floor))>.06 or abs(slope)>.11 or abs(rake)>.10:
            return False
        # Front is local +X. Keep all props collected by paint/material rather
        # than by car, so a group of cars needs a small fixed set of draw calls.
        model='parkedCars';label='Parked vehicles';h=roof/1.5;body='car'+paint
        def pos(i,j,k):
            return p3(site+u*i+v*j,base+slope*i+rake*j+k)
        def loc(i,j,k):return pos(a*i,b*j,h*k)
        def face(mat,*points):
            batch(mat,model,label,points,[0,1,2,0,2,3] if len(points)==4 else [0,1,2])
        def shell(sections,material):
            verts=[p for section in sections for p in section];n=len(sections[0]);inds=[]
            for row in range(len(sections)-1):
                for i in range(n):
                    j=(i+1)%n;ip=row*n+i;jp=row*n+j
                    inds.extend((ip,jp,jp+n,ip,jp+n,ip+n))
            end=(len(sections)-1)*n
            for i in range(1,n-1):inds.extend((0,i+1,i,end,end+i,end+i+1))
            batch(material,model,label,verts,inds)
        # Chamfered bumper, door band and shoulder line taper towards both ends.
        levels=[(-1,.855,.235,.795),(-.926,.978,.200,.902),(-.61,1.,.192,.891),
                (.43,1.,.189,.821),(.76,.963,.205,.797),(.954,.869,.23,.708),(1,.805,.263,.637)]
        lower=[]
        for i,j,bot,top in levels:
            ring=[(-j*.89,bot),(-j,bot+.125),(-j,top-.119),(-j*.93,top),
                  (j*.93,top),(j,top-.119),(j,bot+.125),(j*.89,bot)]
            lower.append([loc(i,z,k) for z,k in ring])
        shell(lower,body)
        # Painted cabin, two sloping end windows and an arched roof.
        lead=.46 if kind!='wagon' else .42
        upper=[]
        for i,j,top in [(tail,.895,.886),(roof_end,.76,1.426),(-.44,.752,1.489),
                        (.055,.76,1.476),(.119,.772,1.416),(lead,.905,.802)]:
            upper.append([loc(i,-j,.74),loc(i,-j,top-.035),loc(i,-j*.76,top),loc(i,j*.76,top),loc(i,j,top-.035),loc(i,j,.74)])
        # Only the roof skin is needed. The dark panes below fill the sides.
        for idx,(left,right) in enumerate(zip(upper,upper[1:])):
            for edge in (1,2,3):
                face('glass' if idx in (0,4) else body,left[edge],right[edge],right[edge+1],left[edge+1])
        for s in (-1,1):
            cb=loc(tail,s*.895,.851);cf=loc(lead,s*.905,.767)
            ct=loc(roof_end,s*.760,1.391);ft=loc(.119,s*.772,1.381)
            # Close the arched painted rail between the window line and roof.
            k=1 if s<0 else 4
            face(body,ct,upper[2][k],upper[3][k],ft)
            # Window lower rail and end pillars. Distinct glass panels leave a
            # narrow painted rear quarter and a black B pillar in the middle.
            def win(x,y):
                return (1-y)*((1-x)*cb+x*cf)+y*((1-x)*ct+x*ft)
            face(body,loc(tail,s*.89,.717),loc(lead,s*.90,.714),cf,cb)
            def slab(l1,l2,r1,r2,mat):
                face(mat,win(l1,0),win(r1,0),win(r2,1),win(l2,1))
            slab(0,0,.105,.075,body)
            if kind=='wagon':
                slab(.105,.075,.256,.235,'window')
                slab(.256,.235,.278,.256,'carTrim')
                slab(.278,.256,.49,.54,'window')
            else:slab(.105,.075,.49,.54,'window')
            slab(.49,.54,.527,.585,'carTrim')
            slab(.527,.585,.947,.951,'glass')
            slab(.947,.951,1,1,body)
            # Narrow sill, handles and painted side mirrors.
            face('carTrim',loc(-.58,s*1.003,.279),loc(.453,s*1.003,.278),loc(.452,s*1.003,.344),loc(-.58,s*1.003,.345))
            # Two-panel side doors follow the seam just below the B pillar.
            face('carHub',loc(-.16,s*1.003,.338),loc(-.152,s*1.003,.338),loc(-.152,s*1.003,.718),loc(-.16,s*1.003,.718))
            for x0 in (-.446,-.049):
                face('carChrome',loc(x0,s*1.005,.68),loc(x0+.073,s*1.005,.68),loc(x0+.073,s*1.005,.71),loc(x0,s*1.005,.71))
            cube(loc(.258,s*1.019,.94),(.17,.097,.171),body,model,label,[u[0],0,-u[1]])
            if kind in ('suv','wagon'):
                q=loc(-.44,s*.57,1.509)
                face('carTrim',loc(roof_end+.01,s*.57,1.428),q,q+[0,.043,0],loc(roof_end+.01,s*.57,1.469))
                face('carTrim',q,loc(.04,s*.57,1.477),loc(.04,s*.57,1.52),q+[0,.043,0])
            # Head and tail lamps wrap from the end cap onto each shoulder.
            for f,lo,hi,mat,end,side,wide in ((1,.462,.59,'carLens',.805,.943,.888),(-1,.542,.733,'carRed',.855,-.912,.992)):
                p=loc(f*1.004,s*end,lo);q=loc(f*1.004,s*end,hi)
                face(mat,loc(f*1.004,s*.48,lo-.018),p,q,loc(f*1.004,s*.445,hi))
                face(mat,p,loc(side,s*wide,lo+.045),loc(side,s*wide,hi+.033),q)
        # Front intake, rear trim and plain blank registration inserts.
        face('carTrim',loc(1.005,-.58,.293),loc(1.005,.58,.293),loc(1.005,.447,.444),loc(1.005,-.447,.444))
        face('carTrim',loc(1.003,-.81,.438),loc(1.003,.81,.438),loc(1.003,.80,.606),loc(1.003,-.80,.606))
        face('carTrim',loc(-1.003,-.86,.288),loc(-1.003,.86,.288),loc(-1.003,.855,.35),loc(-1.003,-.855,.35))
        face('carTrim',loc(-1.003,-.32,.393),loc(-1.003,.32,.393),loc(-1.003,.345,.558),loc(-1.003,-.345,.558))
        face('carChrome',loc(1.006,-.45,.503),loc(1.006,.45,.503),loc(1.006,.45,.536),loc(1.006,-.45,.536))
        for f in (-1,1):
            plate=.42 if f<0 else .355
            face('carLens',loc(f*1.009,-.255,plate),loc(f*1.009,.255,plate),loc(f*1.009,.255,plate+.091),loc(f*1.009,-.255,plate+.091))
        # Twelve-sided tread and alloy faces. Separate suspension follows the exact
        # triangulated pavement, even across a LiDAR grid diagonal.
        for (i,j),contact in zip(supports,floor):
            s=1 if j>0 else -1
            base3=p3(site+u*i+v*j,float(contact+r-.004))
            axis=np.array([u[0],0.,-u[1]]);normal=np.array([v[0],0.,-v[1]])*s
            n=12
            arc=[r*(axis*math.cos(math.tau*k/n)+np.array([0,math.sin(math.tau*k/n),0])) for k in range(n)]
            wheel=[base3+normal*d+vec0 for d in (-.11,.133) for vec0 in arc]
            idx=[]
            for k in range(n):
                nxt=(k+1)%n;idx.extend([k,nxt,nxt+n,k,nxt+n,k+n])
            for k in range(1,n-1):idx.extend((0,k+1,k,n,n+k,n+k+1))
            batch('carRubber',model,label,wheel,idx)
            # Light wheel rim with a darker centre and six short spokes.
            hub=base3+normal*.139
            for radius,offset,mat in ((.656,0,'carChrome'),(.496,.003,'carTrim')):
                batch(mat,model,label,[hub+normal*offset+radius*q for q in arc],[j0 for k in range(1,n-1) for j0 in (0,k,k+1)])
            hub+=normal*.007
            for k in range(0,n,2):
                face('carHub',hub,hub+arc[k]*.56,hub+arc[(k+1)%n]*.56)
        placed.append(foot)
        obstacle(foot,'Parked '+kind,float(min(floor)-.1),float(max(floor)+roof))
        return True
    for district,slots in rows.items():
        counts[district]=sum(bool(place(*slot)) for slot in slots)
    detail_meta['parked_vehicles']={'count':len(placed),'areas':counts,'basis':'Parking parcels and rows from existing orthophoto. Generic unbranded original vehicles, with assumed colours and spacing.'}

_parked_vehicles()
del _parked_vehicles
