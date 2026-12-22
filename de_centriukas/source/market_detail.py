"""Local December appearance from the supplied 3242–3251 photos, orthophoto and OSM.
Run inside detail_model.py before its final batch flush. No photographs are embedded.
"""
def _finish_flower_market():
    flower_id = 'B667418893'
    shop_id = 'B108319006'
    hall_id = 'B108318987'
    by_id = {r['id']: r for r in records}
    local_rng = random.Random(303028)
    COL.update({
        'floristRoof': '#dbd6ca', 'floristSeam': '#aa9e8a',
        'floristTube': '#898175', 'floristCrate': '#bead88',
        'floristIron': '#9b876a', 'floristWood': '#75462e',
        'floristBrown': '#4c3329', 'floristGlass': '#383f3d',
        'floristLilac': '#9f7793', 'floristTulip': '#cc737d',
        'floristCream': '#e5dbc6', 'floristRed': '#aa3839',
        'floristOchre': '#dfa950', 'floristLeaf': '#465d3b',
        'floristPine': '#2d513f', 'floristTeal': '#25626b',
        'floristAwning': '#c5c1b6', 'floristTwigs': '#695043',
    })
    def axis(vec):
        return [vec[0],0.,-vec[1]]
    def quad(mat, grp, pts, label='Flower market'):
        batch(mat,grp,label,pts,[0,1,2,0,2,3])
    def upright(p,lo,hi,r,mat='floristTube',grp=flower_id):
        rod(p3(p,lo),p3(p,hi),r,mat,grp,'Market structure',5)
    def edge_frame(grp, pick_a, pick_b):
        # Resolve high precision endpoints from the same footprint as the building.
        pts=np.asarray(max(polys(record_shapes[grp]),key=lambda v:v.area).exterior.coords)
        def closest(xy):
            return pts[np.argmin(np.linalg.norm(pts-px(*xy),axis=1))]
        a,b=closest(pick_a),closest(pick_b)
        u=unit(b-a)
        n=np.array([-u[1],u[0]])
        if record_shapes[grp].contains(Point((a+b)/2+n*.07)): n=-n
        return a,b,u,n,float(np.linalg.norm(b-a))
    # Retain general courtyard elevations. Remove only the repeated glazing units
    # on the two specifically redrawn sides. Nothing is subtracted from the volumes.
    south = edge_frame(shop_id,(356,479),(403,476))
    front = edge_frame(hall_id,(234,467),(350,458))
    def strip_glazing(grp, basis):
        a,b,u,n,length=basis
        for key in list(detail_batches):
            cat,g,name=key
            if g!=grp or name not in {'Window frames','Window glass','Window mullion','Protective grilles','Door frames','Door glazing'}:
                continue
            vs,ii=detail_batches[key]
            if len(vs)%24 or len(ii)!=len(vs)//24*36: continue
            v3=np.asarray(vs).reshape(-1,8,3)
            centers=v3.mean(axis=1)
            relative=np.stack([centers[:,0]+cx,cy-centers[:,2]],axis=-1)-a
            skip=(relative@u>-.01)&(relative@u<length+.01)&(np.abs(relative@n)<.29)
            keep=np.nonzero(~skip)[0]
            if not len(keep):
                del detail_batches[key]
                continue
            reshaped=np.asarray(ii,dtype=int).reshape(-1,36)[keep] + ((np.arange(len(keep))-keep)*8)[:,None]
            detail_batches[key]=(v3[keep].ravel().tolist(),reshaped.ravel().tolist())
    strip_glazing(shop_id,south)
    strip_glazing(hall_id,front)

    # Rear at number 30. Four dark, timber-framed, two-pane bays, pale linked
    # rings in front of the glass, a high split light, coping and exterior wire.
    a,b,u,n,L=south
    roof=by_id[shop_id]['roof_abs_m']-BASE
    y=height(*((a+b)/2))+.13
    def line(x0,x1,d,y0,y1,mat,dep=.05,grp=shop_id):
        panel(a+u*x0+n*d,a+u*x1+n*d,y0,y1,mat,grp,'Market facade',dep)
    def ribbon(start,end,width,mat,grp=shop_id):
        # Flat iron strips, rather than many cylinders per window.
        s=np.asarray(start);t=np.asarray(end);d=unit(t-s)
        ortho=unit(np.cross(d,axis(n)))*width*.5
        quad(mat,grp,[s-ortho,t-ortho,t+ortho,s+ortho],'Market facade')
    def wrought(x,z):
        return p3(a+u*x+n*.21,z)
    line(0,L,.09,roof-.045,roof+.045,'darkMetal',.235)
    line(.05,L-.1,.070,y-.40,y+.25,'plinth',.12)
    # The upper LiDAR patch steps out a short way behind the lower façade.
    upper=next((x for x in by_id[shop_id]['roof_patches'] if x['rise_m']>2.7),None)
    if upper:
        patch=recshape(upper)
        target=a+u*(L*.61)
        s0=patch.boundary.interpolate(patch.boundary.project(Point(target)))
        d0=float((np.array(s0.coords[0])-a)@n)
        if -1.6<d0<.08:
            cx0=L*.61
            line(cx0-1.10,cx0+1.10,d0+.18,roof+.09,roof+1.96,'floristBrown',.135)
            line(cx0-1.02,cx0+.12,d0+.27,roof+.17,roof+1.86,'frame')
            line(cx0+.21,cx0+1.01,d0+.27,roof+.17,roof+1.86,'balconyPattern')
            line(cx0-1.15,cx0+1.15,d0+.26,roof+.065,roof+.125,'darkMetal',.21)
        # The upper row that can be seen above the screen in photos 3245–47.
        # Fit each panel to its LiDAR step independently (some steps are only
        # half a metre wide). Keep the back reveal in contact with the mesh.
        for r0,r1 in [((405,458),(459,456)),((462,458),(505,499)),((532,504),(535,539))]:
            c0=px(*r0);c1=px(*r1);du=unit(c1-c0);dn=np.array([du[1],-du[0]])
            light_count=round(np.linalg.norm(c1-c0)/3.18)
            for k in range(light_count):
                mid=c0+(c1-c0)*((k+.48)/light_count)
                distances=[]
                for along in (-.81,-.4,0,.4,.81):
                    center=mid+du*along
                    start=center+dn*2
                    segment=LineString([start,center-dn*2]).intersection(patch)
                    if segment.is_empty:break
                    distances.append(2-segment.distance(Point(start)))
                if len(distances)!=5 or max(distances)-min(distances)>.69:continue
                center=mid+dn*max(distances)
                amin=roof+.81;amax=min(roof+2.55,upper['height_abs_m']-BASE-.38)
                for d,w,lo,hi,mat,depth in [(-.30,1.82,amin-.07,amax+.08,'brickDark',.66),
                    (.044,1.74,amin-.025,amax+.033,'frame',.068),
                    (.105,1.62,amin+.04,amax-.023,'glass2' if k%4 else 'balconyGlazing',.052),
                    (.151,.067,amin,amax,'frame',.055),(.107,1.82,amin-.085,amin-.033,'darkMetal',.235)]:
                    pos=center+dn*d
                    panel(pos-du*w/2,pos+du*w/2,lo,hi,mat,shop_id,'Market facade',depth)
    for j in range(4):
        center=L*(.121+j*.156)
        w=L*.136
        x1,x2=center-w*.5,center+w*.5
        lo,hi=y+1.00,y+2.67
        line(x1-.055,x2+.055,.057,lo-.08,hi+.09,'floristBrown',.10)
        line(x1,x2,.120,lo,hi,'floristGlass' if j!=1 else 'balconyDark')
        split=x1+w*(.43 if j%2==0 else .59)
        line(split-.05,split+.05,.163,lo,hi,'floristWood')
        line(x1-.10,x2+.10,.12,lo-.115,lo-.047,'darkMetal',.24)
        line(x1-.10,x2+.10,.095,hi+.075,hi+.15,'brickDark',.16)
        # Rhombic links with octagonal hoops. Thin strips reuse a single draw group.
        for col in range(6):
            xc=x1+w*(col+.5)/6
            for row in range(4):
                z=lo+(hi-lo)*(row+.5)/4
                ring=[wrought(xc+.101*math.cos(jj*math.pi/4),z+.11*math.sin(jj*math.pi/4)) for jj in range(8)]
                for k in range(8):ribbon(ring[k],ring[(k+1)%8],.016,'floristIron')
                for side in (-1,1):
                    for up in (-1,1):
                        ribbon(wrought(xc+side*.071,z+up*.078),wrought(xc+side*w/12,z+up*(hi-lo)/8),.015,'floristIron')
    for off,mat in [(0,'charcoal'),(.03,'darkMetal')]:
        start,end=.02,L*.714
        line(start,end,.165,roof-1+off,roof-.98+off,mat,.035)
        upright(a+u*(end+off)+n*.16,y,roof-.98,.023,mat,shop_id)
    line(L*.748,L,.143,roof-1.17,roof-1.135,'frame')
    upright(a+u*(L*.748)+n*.143,y,roof-1.14,.026,'frame',shop_id)
    for f in [0,.16]:
        points=[p3(a+u*t+n*.175,roof-1-.45*math.sin(math.pi*i/10)-f*math.sin(math.pi*i/10)) for i,t in enumerate(np.linspace(L*.5,L*.712,11))]
        for left,right in zip(points,points[1:]):ribbon(left,right,.018,'metal')
    # Folded display racks and two-tier, weathered work table below the ironwork.
    for j in range(5):
        c=a+u*(1.15+j*1.78)
        bottom=height(*c)+.10
        x1=c-u*.76;x2=c+u*.76
        for sign in (-1,1):
            q=c+u*.76*sign
            for edge in (.025,.43):
                rod(p3(q+n*edge,bottom-.055),p3(q+n*.145,bottom+.80),.015,'metal',shop_id,'Market facade',4)
        for k in range(4):
            q1=x1+n*(.395-k*.076);q2=x2+n*(.395-k*.076)
            rod(p3(q1,bottom+.18+.189*k),p3(q2,bottom+.18+.189*k),.017,'floristIron',shop_id,'Market facade',4)
            if j<2 and k%2==0:
                cube(p3(c+n*.245,bottom+.18+.189*k),(1.60,.045,.41),'benchWood',shop_id,'Market facade',axis(u))
    by_id[shop_id]['facade']+='; market-side red masonry, high split window and four linked-ring grille bays after December photos'

    # The shop strip by the food hall. Its pale awning roof, white frames,
    # ventilators and winter hedge are detailed only on the photographed side.
    a,b,u,n,L=front
    level=by_id[hall_id]['roof_abs_m']-BASE
    for m in meshes:
        if m['group']!=hall_id:continue
        if m['cat']=='roof':m.update(cat='canopy',color=COL['canopy'])
    by_id[hall_id]['facade']='Market hall, pale roof with a red-brick commercial frontage and white joinery. Sign and appliance positions approximate.'
    x0=max(0.,L*.23); x1=L-.20
    def shop(xl,xr,d,z0,z1,mat,depth=.06):
        line(xl,xr,d,z0,z1,mat,depth,hall_id)
    shop(x0,x1,.07,level-3.35,level+.44,'brick',.15)
    shop(x0,x1,.073,level+.45,level+.52,'darkMetal',.25)
    shop(x0,x1,.152,level-.45,level-.39,'curb',.13)
    for j in range(11):
        w=(x1-x0)/11
        x=x0+(j+.50)*w
        entry=j in (2,8)
        lo=height(*(a+u*x))+.18 if entry else level-2
        hi=level-.49
        shop(x-w*.442,x+w*.442,.17,lo-.03,hi+.035,'white',.075)
        shop(x-w*.415,x+w*.415,.22,lo+.045,hi-.04,'floristGlass' if entry else ('glass2' if j%3==0 else 'balconyGlazing'))
        shop(x-.032,x+.032,.264,lo,hi,'white')
        if entry:
            shop(x-w*.418,x+w*.418,.269,hi-.32,hi-.28,'white')
            shop(x-w*.418,x+w*.418,.269,lo+.57,lo+.64,'white')
        if j in (1,5,9):
            c=a+u*x+n*.37
            cube(p3(c,level+.034),(.84,.55,.44),'frame',hall_id,'Market facade',axis(u))
            rod(p3(c+n*.215,level+.044),p3(c+n*.26,level+.044),.208,'darkMetal',hall_id,'Market facade',10)
            for i in range(-2,3):
                shop(x-.152,x+.153,.642,level+.04+i*.059,level+.05+i*.059,'frame',.02)
        if j in (3,7):
            label,bg,fg=('ŽUVYS','#236779','#f1f0e2') if j==3 else ('MĖSINĖ','#55392f','#e3c698')
            sign_face(a+u*x+n*.273,u,n,level-.32,level+.34,w*.94,label,bg,fg,hall_id)
        if j in (1,2):
            A=a+u*(x-w*.5);D=A+u*w
            quad('floristTeal',hall_id,[p3(A+n*.22,level-.35),p3(D+n*.22,level-.35),p3(D+n*1.35,level-.59),p3(A+n*1.35,level-.59)],'Market facade')
            shop(x-w*.50,x+w*.50,1.35,level-.72,level-.58,'floristTeal')
        if j not in (1,2,8):
            # Thin twigs over a dark, irregular clipped hedge.
            half=w*.498
            q=a+u*x+n*.78
            g0=height(*q)+.12
            for kk in range(6):
                height0=local_rng.uniform(.46,.69)
                pc=q+u*(kk-2.5)*w/6+n*local_rng.uniform(-.045,.045)
                cube(p3(pc,g0+height0/2-.025),(w*.163,height0,.465),'floristTwigs' if kk%3 else 'leafLitter',hall_id,'Market facade',axis(u))
            for k in range(20):
                t=q+u*local_rng.uniform(-half,half)+n*local_rng.uniform(.03,.31)
                ttop=t+u*local_rng.uniform(-.22,.22)+n*.05
                rod(p3(t,g0+.26),p3(ttop,g0+local_rng.uniform(.75,.95)),.018,'bark',hall_id,'Market facade',3,.004)

    # Replace the first-pass tent only, preserving its counter footprints and
    # their existing collision records. A mitered elbow avoids overlapping gables.
    for key in list(detail_batches):
        if key[1]==flower_id: del detail_batches[key]
    def tube(p,q,r=.022,mat='floristTube'):
        rod(p,q,r,mat,flower_id,'Market structure',4)
    def canopy_run(pts,width,offset=0.,full=True):
        route=[px(*pt) for pt in pts]
        sides=[]
        segments=[unit(b-a) for a,b in zip(route,route[1:])]
        for j,q in enumerate(route):
            u0=segments[max(0,j-1)];u1=segments[min(j,len(segments)-1)]
            avg=unit(u0+u1)
            sides.append(np.array([-avg[1],avg[0]])*width*.5/max(.67,float(np.dot(avg,u1))))
        def level(q):return height(*q)+2.64+offset
        rise=width*.136
        def truss(q,side):
            h=level(q)
            left=p3(q-side,h-.04);right=p3(q+side,h-.04);top=p3(q,h+rise-.045)
            tube(left,right,.033)
            for s in (-1,1):
                edge=q+side*s
                upright(edge,height(*edge)+.05,h,.043)
                tube(p3(edge,h-.03),top,.039)
                tube(p3(edge,h-.48),p3(q+side*s*.78,h-.05),.022)
                # The diagonal web is open, as in the canopy interior photo.
                A=p3(q,h-.04)
                for k in range(1,5):
                    t=k/4
                    D=p3(q+side*s*t,h-.04+(rise*(1-t) if k%2 else 0))
                    tube(A,D,.018)
                    A=D
        for j,(A,D) in enumerate(zip(route,route[1:])):
            u0=segments[j]
            nsec=max(1,round(np.linalg.norm(D-A)/3.45))
            for k in range(nsec):
                f0=k/nsec;f1=(k+1)/nsec
                q0=A*(1-f0)+D*f0;q1=A*(1-f1)+D*f1
                w0=sides[j]*(1-f0)+sides[j+1]*f0
                w1=sides[j]*(1-f1)+sides[j+1]*f1
                h0,h1=level(q0),level(q1)
                R0=p3(q0,h0+rise);R1=p3(q1,h1+rise)
                if not full:
                    # Suspended lighter panels have paired cross-ties at the seams.
                    for sign in (-1,1):
                        e=p3(q0+w0*sign,h0-.04)
                        tube(e,R0-[0,.045,0],.033)
                    tube(p3(q0-w0,h0-.04),p3(q0+w0,h0-.04),.025)
                    if k==0 or k==nsec-1:
                        for sign in (-1,1):
                            site=q0+w0*sign
                            upright(site,height(*site)+.06,h0,.038)
                if full:
                    truss(q0,w0)
                    if j==len(segments)-1 and k==nsec-1:truss(q1,w1)
                for s in (-1,1):
                    verge0=q0+w0*s;verge1=q1+w1*s
                    E0=p3(verge0,h0);E1=p3(verge1,h1)
                    quad('canopy' if (k+j)%4!=1 else 'floristRoof',flower_id,[E0,E1,R1,R0])
                    quad('floristAwning',flower_id,[E0,E1,p3(verge1,h1-.185),p3(verge0,h0-.185)])
                    tube(E0,E1,.035)
                    tube(E0,R0,.021,'floristSeam')
                    if full:
                        tube((E0+R0)/2-[0,.045,0],(E1+R1)/2-[0,.045,0],.024)
                tube(R0,R1,.027)
                if full:
                    # Ladder tray immediately above a warm fluorescent fitting.
                    top0=p3(q0,h0-.04);top1=p3(q1,h1-.04)
                    for side in (-1,1):
                        vec0=np.array([-u0[1],0,-u0[0]])*.18*side
                        tube(top0+vec0,top1+vec0,.022)
                    center=(q0+q1)/2
                    h=(h0+h1)/2-.11
                    cube(p3(center,h),(1.54,.085,.29),'frame',flower_id,'Market structure',axis(u0))
                    cube(p3(center,h-.06),(1.46,.06,.18),'light',flower_id,'Market structure',axis(u0))
        for idx in (0,-1):
            q=route[idx];side=sides[idx];h=level(q)
            batch('floristRoof',flower_id,'Flower market',[p3(q-side,h),p3(q+side,h),p3(q,h+rise)],[0,1,2])
    canopy_run([(266,523),(291,570),(348,620)],7.2)
    canopy_run([(357,507),(328,557),(355,594)],6.2)
    # Adjoining canopy over the central bend and the transverse strip by 28B.
    canopy_run([(278,504),(295,544),(314,573),(352,605)],6.55,.18,False)
    canopy_run([(299,510),(330,507),(356,505)],5.24,.04,False)
    # A range of muted flower colours, dark greens and cream fluted buckets.
    blooms=['floristTulip','floristCream','floristRed','floristOchre','floristCream','floristLilac','white']
    # Light canvas and open stands alternate at the back, as on the winter photos.
    # Place each screen behind a counter only. Never bridge the aisle.
    arms=[LineString([px(*xy) for xy in edges]) for edges in [[(266,523),(291,570),(348,620)],[(357,507),(328,557),(355,594)]]]
    counters=[q for q in obstacles if q['id']=='flower counter']
    for j,item in enumerate(counters):
        ring=np.array([[cx+xx,cy-zz] for xx,zz in item['poly'][0]])
        p=ring.mean(axis=0)
        edges=np.roll(ring,-1,axis=0)-ring
        vec0=unit(max(edges,key=np.linalg.norm))
        nn=np.array([-vec0[1],vec0[0]])
        ax=axis(vec0)
        floor0=height(*p)+.15
        h0=floor0+.64+(j%3)*.035
        lane=min(arms,key=lambda l:l.distance(Point(p)))
        closest=lane.interpolate(lane.project(Point(p)))
        out=nn if np.dot(p-np.asarray(closest.coords[0]),nn)>0 else -nn
        c=p+out*.455
        # Outer windscreen is generally down. The inside of the market is
        # kept open so that neighboring displays form a single sales hall.
        outside=np.dot(out,unit(p-px(308,551)))>.28
        if (outside and j%5!=0) or (not outside and j%7==3):
            endA=c-vec0*1.087;endB=c+vec0*1.087
            high=height(*closest.coords[0])+2.65
            panel(endA,endB,floor0-.095,high,'floristAwning' if j%3 else 'floristRoof',flower_id,'Market structure',.04)
            for pp in [endA,endB]:upright(pp,floor0-.065,high,.036)
            for hh in [high-.11,high-.65]:
                tube(p3(endA-out*.04,hh),p3(endB-out*.04,hh),.021,'floristSeam')
        # A low plinth and the individual crate face are aligned to the recorded stall.
        cube(p3(p,(floor0+h0)/2-.04),(2.17,h0-floor0+.08,.95),'pot',flower_id,'Flower counters',ax)
        cube(p3(p,h0),(2.20,.09,1.00),'floristCrate',flower_id,'Flower counters',ax)
        for side in (-1,1):
            center=p+nn*side*.484
            cube(p3(center,h0-.282),(2.10,.36,.025),'floristCrate' if j%4 else 'floristBrown',flower_id,'Flower counters',ax)
            for k in range(3):
                cube(p3(center+nn*side*.018+vec0*(k-1)*.674,h0-.218),(.233,.052,.033),'floristBrown',flower_id,'Flower counters',ax)
        for k in range(5):
            spot=p+vec0*(k-2)*.411+nn*(.13 if k%2 else -.13)
            rim=h0+.39+local_rng.uniform(-.045,.074)
            top=rim+local_rng.uniform(.28,.50)
            if j%7==4 and k<3:
                # Small conifers, set into the counter like the festive displays.
                for t in range(3):
                    rod(p3(spot,h0+.05+t*.178),p3(spot,top-.25+t*.16),.226-.038*t,'floristPine' if t%2==0 else 'needleGreen',flower_id,'Flower counters',6,.016)
                continue
            rod(p3(spot,h0+.04),p3(spot,rim),.106,'floristCream' if k%3 else 'frame',flower_id,'Flower counters',6,.151)
            rod(p3(spot,rim-.035),p3(spot,top-.045),.065,'floristLeaf' if j%2 else 'floristPine',flower_id,'Flower counters',5,.132)
            for t in range(5):
                theta=math.tau*(t*.2+k*.07)
                dr=np.array([math.cos(theta),math.sin(theta)])
                tangent=np.array([-dr[1],dr[0]])*.075
                mid=spot+dr*.133
                z0=rim+(top-rim)*.47
                tip=p3(spot+dr*local_rng.uniform(.16,.27),top-local_rng.uniform(.005,.15))
                quad('needleGreen' if (j+t)%3 else 'floristPine',flower_id,[p3(spot,rim-.012),p3(mid+tangent,z0),tip,p3(mid-tangent,z0)],'Flower counters')
            mat=blooms[(j*3+k//2+local_rng.randint(0,1))%len(blooms)]
            for t in range(3):
                angle=math.tau*(t/3+.165*k)
                q=spot+np.array([math.cos(angle),math.sin(angle)])*.097
                z=top+local_rng.uniform(-.004,.072)
                # Low-poly heads with an uneven raised centre.
                vs=[p3(q,z+.052),p3(q,z-.119)]+[p3(q+np.array([math.cos(s*math.tau/5+angle),math.sin(s*math.tau/5+angle)])*.116,z+(-.042 if s%2==0 else .024)) for s in range(5)]
                batch(mat if t!=2 or j%3 else 'floristCream',flower_id,'Flower counters',vs,[e for i in range(5) for e in (0,i+2,(i+1)%5+2,1,(i+1)%5+2,i+2)])
    detail_meta['market'].update({'status':'White tent roofs and flower counters interpreted from the 2024 orthophoto and December user references. Footprints retained, material and structural details approximate.','counter_count':len(counters)})
    # Fallen leaves remain on the surveyed tree island only. Existing walkways and
    # asphalt are deliberately left clear, and no new surface level is introduced.
    grove=make_valid(Polygon(ways['672402618']['xy']))
    ground_leaf=grove.difference(unary_union([pave_union,road_union,parking_union,struct,cycle_union]))
    drape('Market grove fallen leaves','leafLitter',ground_leaf,.062)

    # The low, sloping masonry divider in frames 3245–47 separates the grove
    # from the service court. Fit to the mapped tree polygon, leaving footways,
    # roads, parking and existing trunks clear. Dimensions are visual estimates.
    edge=LineString([px(*xy) for xy in [(405.8,481.2),(438.6,510.8),(484.7,555.7),(486.6,616.4)]])
    conflicts=unary_union([pave_union.buffer(.45),road_union.buffer(.4),parking_union.buffer(.35),struct.buffer(.18),
                           *[Point(p).buffer(.48) for p in tree_locations if edge.distance(Point(p))<1.6]])
    pieces=polys(edge.buffer(.14,cap_style=2,join_style=2).difference(conflicts))
    for section in pieces:
        if section.area<.35:continue
        outline=section.segmentize(1.6)
        def bottom(x,y):return height(x,y)-.12
        def plinth(x,y):return height(x,y)+.235
        # The masonry coping follows a straight grade, independent of the
        # small bumps in the scan of the ground underneath.
        top_a=height(*edge.coords[0])+2.53
        top_b=height(*edge.coords[-1])+.62
        def high(x,y):
            t=edge.project(Point(x,y),normalized=True)
            cap=top_a-.47*min(1.,t/.68)+(top_b-top_a+.47)*max(0.,(t-.68)/.32)
            return max(height(x,y)+.48,cap)
        def top(x,y):return high(x,y)+.074
        walls('Market grove concrete footing','plinth',outline,bottom,plinth,shop_id)
        walls('Market grove screen wall','brick',outline,plinth,high,shop_id)
        walls('Market grove coping','darkMetal',outline,high,top,shop_id)
        surf('Market grove coping','darkMetal',outline,top,shop_id)
        obstacle(section,'Market grove screen wall',min(bottom(*pt) for pt in section.exterior.coords),max(top(*pt) for pt in section.exterior.coords))
    detail_meta['market']['grove_screen']='Slope and materials from user imagery. Alignment inferred at edge of mapped grove, away from lanes and footways.'
    # Bare branches around the slope. Local branches follow the type and colour
    # of the surrounding winter scene. Tree locations are interpolated.
    extra_trees=0
    for xy in [(405,508),(417,522),(442,530),(455,551),(476,570),(467,600),(456,559),(429,579),(375,570),(410,592),(409,564),(404,546),(368,544)]:
        site=px(*xy);pt=Point(site)
        if not ground_leaf.buffer(-1.3).contains(pt) or edge.distance(pt)<1.9 or min(np.linalg.norm(site-other) for other in tree_locations)<3.15:continue
        tree_locations.append(site);extra_trees+=1
        floor=height(*site)
        sample_h=float(sample(dsm,[site[0]],[site[1]],.5)[0])-BASE-floor
        Htree=min(11.25,max(5.85,sample_h))
        trunk=p3(site,floor);stem=trunk+[local_rng.uniform(-.27,.27),Htree*.69,local_rng.uniform(-.24,.24)]
        rod(trunk,stem,.168,'bark','trees','Bare deciduous trunks',6,.062)
        for k in range(7):
            t=math.tau*k/7+local_rng.uniform(-.4,.4)
            dir0=np.array([math.cos(t),0,math.sin(t)])
            lateral=np.array([-dir0[2],0,dir0[0]])
            root=trunk+(stem-trunk)*(.49+.079*k)
            elbow=root+dir0*local_rng.uniform(.72,1.54)+[0,Htree*.19,0]
            rod(root,elbow,.067,'bark','trees','Main branches',4,.033)
            for s in (-1,1):
                tip=elbow+dir0*local_rng.uniform(.5,1.6)+lateral*s*local_rng.uniform(.24,.89)+[0,Htree*local_rng.uniform(.12,.25),0]
                rod(elbow,tip,.037,'twig','trees','Branch tips',4,.007)
        obstacle(pt.buffer(.17,quad_segs=5),'tree trunk',floor,floor+Htree)
    detail_meta['environment']['bare_trees']+=extra_trees

_finish_flower_market()
del _finish_flower_market
