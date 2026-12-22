"""Street-level transit detail pass for the V01 viewer.
The reference photographs and orthophoto inform the style of the original
geometry. Small fixtures and support dimensions are visual approximations.
Uses the shared detail_model environment before its geometry batch flush.
"""
def _finish_transit():
    COL.update({
        'bridgeSteel':'#586066','bridgeEdge':'#40494f','bridgeZinc':'#b0b7b7',
        'bridgePost':'#9fa9aa','bridgePaint':'#dbdbd1','bridgePale':'#c5c6bc',
        'transitNavy':'#253c50','transitGlassDark':'#405762','shelterGlass':'#8ba4a6',
        'stopBlue':'#19558e','stopIvory':'#e5e5dd','stopPaper':'#c6cdcb',
        'kioskSteel':'#7e8883','kioskPanel':'#bac3bc','kioskGlass':'#425258',
        'trussZinc':'#adb8b9','trussShadow':'#73878a','kioskCap':'#5f6b6b',
    })
    # These solid generic blocks are superseded by slender pickets and framed panels.
    meshes[:]=[m for m in meshes if not (m['group']=='bridge' and m['name'].startswith('Viaduko atitvaras'))]
    for key in list(detail_batches):
        if key[1]=='stop':
            del detail_batches[key]
    up=np.array([0.,1.,0.])
    def axis(q):return np.array([q[0],0.,-q[1]])
    def sq(p,sz,mat,ax,grp='bridge'):
        cube(p,sz,mat,grp,'Street furniture' if grp=='stop' else 'Viaduct fittings',ax)
    def line(p,q,r,mat,grp='bridge',sides=5,tip=None):
        rod(p,q,r,mat,grp,'Transport structures',sides,tip)
    def quad(points,mat,grp='bridge'):
        batch(mat,grp,'Transport panels',points,[0,1,2,0,2,3])
    def beam(p,q,depth,width,mat,grp='bridge'):
        n=unit(np.cross(q-p,up))*width*.5
        h=up*depth*.5
        v=[p-n-h,q-n-h,q-n+h,p-n+h,p+n-h,q+n-h,q+n+h,p+n+h]
        batch(mat,grp,'Transport beams',v,[0,2,1,0,3,2,4,5,6,4,6,7,0,1,5,0,5,4,3,7,6,3,6,2,0,4,7,0,7,3,1,2,6,1,6,5])
    # Compute offsets from the actual slope and alignment of the existing deck.
    a,b=np.array(bridge.coords[0]),np.array(bridge.coords[-1])
    u=unit(b-a);n=np.array([-u[1],u[0]]);L=bridge.length
    U=axis(u);N=axis(n)
    def on(s,t,y=0):
        q=a+u*s+n*t
        return p3(q,deckh(*q)+y)
    def longitudinal(t,y,depth,width,mat,s=.03,e=None):
        beam(on(s,t,y),on(L-.03 if e is None else e,t,y),depth,width,mat)
    for side in (-1,1):
        # Fascia and concrete coping. A light paver band sits on the earlier deck.
        longitudinal(side*11.87,-.33,.79,.24,'bridgeEdge')
        longitudinal(side*11.68,.09,.16,.60,'bridgePale')
        longitudinal(side*11.89,-.60,.064,.30,'bridgeSteel')
        longitudinal(side*7.15,.095,.15,.21,'bridgePale')
        longitudinal(side*9.24,.083,.05,3.98,'squarePaving')
        # Shallow inner crash rail, taller galvanised openwork outer railing.
        for h in (.25,1.24):
            longitudinal(side*11.53,h,.075,.09,'bridgeZinc')
        longitudinal(side*7.33,.66,.20,.13,'bridgePost',1.8,L-1.8)
        longitudinal(side*7.33,.754,.045,.155,'bridgeZinc',1.8,L-1.8)
        count=round(L/2.5)
        for k in range(count+1):
            s=.08+(L-.16)*k/count
            sq(on(s,side*11.53,.705),(.080,1.15,.11),'bridgePost',U)
            if 0<k<count:sq(on(s,side*7.33,.404),(.105,.67,.092),'bridgeSteel',U)
        # Crossed, double-sided slats keep the narrow bars visible at oblique angles.
        for k in range(count*10):
            if k%10==0:continue
            s=.08+(L-.16)*k/(count*10)
            bottom=on(s,side*11.53,.27);top=bottom+up*.96
            for half in (U*.018,N*.017):
                quad([bottom-half,bottom+half,top+half,top-half],'bridgeZinc')
        # The deck is independent of the lower carriageways.
        longitudinal(.105*side,.018,.012,.104,'bridgePaint')
        for s in np.arange(1.,L-1.,6.4):
            longitudinal(side*3.53,.018,.012,.105,'bridgePaint',s,min(s+2.55,L-.2))
        for s in (5.,L*.52,L-5.):
            p=on(s,side*7.87,.10)
            line(p,p+up*.45,.156,'bridgeSteel',sides=7)
            line(p+up*.30,p+up*7.65,.094,'bridgePost',sides=7,tip=.058)
            nodes=[p+up*h-N*side*d for h,d in ((7.65,0),(7.98,.09),(8.27,.33),(8.41,.63),(8.46,1.75))]
            for aa,bb in zip(nodes,nodes[1:]):line(aa,bb,.058,'bridgePost')
            sq(nodes[-1]-N*side*.17,(.85,.13,.31),'bridgeSteel',N)
            sq(nodes[-1]-N*side*.18-up*.074,(.63,.036,.245),'light',N)
    # Piers follow the skew of the avenue. Keep the existing road and walk surfaces clear.
    pier_total=0
    excluded=unary_union([road_union.buffer(.72),holes.buffer(.75),struct.buffer(.8),pave_union.buffer(.64),ramp_line.buffer(1.9)])
    for s in (15.8,40.5,64.9):
        def at_pier(t):return on(s-t*.30,t,-.89)
        beam(at_pier(-10.2),at_pier(10.2),.55,1.72,'concrete')
        for t in (-7.35,7.35):
            head=at_pier(t)-up*.17;xy=np.array(xy3(head));bottom=p3(xy,height(*xy)-.6)
            if head[1]-bottom[1]<.84 or excluded.contains(Point(xy)):continue
            line(bottom,head,.55,'concrete',sides=12)
            line(head-up*.49,head,.55,'concrete',sides=12,tip=.86)
            line(bottom, bottom+up*.79,.65,'concrete',sides=12)
            pier_total+=1
    # Open steel lattice above the existing sloped walkway. No changes to its travel surface.
    ribs=[]
    for i,(pt,y) in enumerate(ramp_points):
        u0=unit(ramp_points[min(i+1,len(ramp_points)-1)][0]-ramp_points[max(i-1,0)][0])
        x0=axis(np.array([-u0[1],u0[0]]))
        c=p3(pt,y)
        rib=[]
        for side in (-1,1):
            foot=c+x0*side*1.39
            top=foot+up*2.83
            line(foot,top,.061,'trussZinc','ramp',6)
            line(foot+up*2.23,top-x0*side*.52,.042,'trussZinc','ramp')
            if ribs:
                prev=ribs[-1][0 if side==-1 else 1]
                line(prev,top,.071,'trussZinc','ramp',6)
                line(prev-up*1.73 if i%2 else prev,top if i%2 else top-up*1.73,.038,'trussZinc','ramp')
            rib.append(top)
        line(*rib,.056,'trussZinc','ramp',6)
        if ribs and i%2:line(ribs[-1][0],rib[1],.032,'trussShadow','ramp')
        ribs.append(rib)
    # Paved platform aprons traced on the embedded orthophoto, clipped at every stair opening.
    platforms=[
        [(845,360),(896,342),(924,349),(962,436),(1025,591),(971,606),(940,602),(906,548),(884,438),(846,396)],
        [(988,214),(1024,209),(1060,302),(1088,330),(1122,366),(1117,408),(1066,399),(1036,364),(1015,289)]]
    for points in platforms:
        raw=poly_px(points)
        pad=raw.difference(unary_union([holes.buffer(.03),road_union,struct,parking_union]))
        drape('Transit platform paving','squarePaving',pad,.174)
        edge=road_union.boundary.buffer(.115,cap_style=2).intersection(raw).difference(holes.buffer(.15)).difference(struct)
        drape('Transit platform kerb','curb',edge,.205)
    # Frame the existing kiosk near the west stop, using its measured footprint.
    kid='B1177467731'
    if kid in record_shapes:
        info=next(r for r in records if r['id']==kid)
        low=info['ground_abs_m']-BASE;high=info['roof_abs_m']-BASE
        for key in list(detail_batches):
            if key[1]==kid:del detail_batches[key]
        for piece in polys(record_shapes[kid]):
            for x1,x2 in zip(piece.exterior.coords,piece.exterior.coords[1:]):
                x1,x2=np.array(x1),np.array(x2);direction=unit(x2-x1)
                normal=np.array([-direction[1],direction[0]])
                if piece.contains(Point((x1+x2)/2+normal*.05)):normal=-normal
                r=x1+normal*.06;q=x2+normal*.06
                def face(a1,b1,bot,top,mat,d=.09):
                    panel(a1,b1,bot,top,mat,kid,'Transit kiosk facade',d)
                face(r,q,low-.40,high,'kioskPanel')
                face(r+normal*.06,q+normal*.06,low+.02,low+.41,'kioskSteel')
                face(r+normal*.10,q+normal*.10,high-.32,high+.05,'kioskCap',.18)
                face(r+normal*.12,q+normal*.12,high+.03,high+.14,'kioskPanel',.24)
                if np.linalg.norm(q-r)>2:
                    ra=r+direction*.16+normal*.07;rb=q-direction*.16+normal*.07
                    face(ra,rb,low+.95,high-.72,'kioskGlass')
                    face(ra+normal*.05,rb+normal*.05,low+.88,low+1.00,'kioskCap',.21)
                    mid=(ra+rb)/2+normal*.06
                    face(mid-direction*.028,mid+direction*.028,low+.98,high-.72,'kioskSteel',.05)
        info['facade']='Grey metal transit kiosk, fitted to the existing footprint and roof height'
    # Two local stop assemblies. Orientation is reversed to face each carriageway.
    for side,ref in ((1,(969,530)),(-1,(1055,330))):
        loc=px(*ref);along=unit(np.array([1.,-2.89]))*side
        normal=np.array([-along[1],along[0]])
        ax=axis(along);grade=height(*loc)+.176
        def at(s,d,h):return p3(loc+along*s+normal*d,grade+h)
        def fitted(s,d,h,sz,mat):
            sq(at(s,d,h),sz,mat,ax,'stop')
        def pole(s,d,top,rad,mat):
            base=loc+along*s+normal*d
            line(p3(base,height(*base)+.10),at(s,d,top),rad,mat,'stop',6)
        fitted(0,0,2.60,(7.12,.15,1.99),'transitNavy')
        fitted(0,0,2.69,(7.16,.045,2.03),'bridgeZinc')
        fitted(0,.945,2.51,(7.02,.06,.12),'bridgeSteel')
        for s in [-3.28,-1.64,0,1.64,3.28]:
            pole(s,-.80,2.57,.056,'transitNavy')
        for s in [-3.28,3.28]:
            pole(s,.76,2.57,.056,'transitNavy')
            quad([at(s,-.78,.24),at(s,.75,.24),at(s,.75,2.5),at(s,-.78,2.5)],'shelterGlass','stop')
            for z in (.22,.97,2.43):fitted(s,0,z,(.07,.053,1.61),'transitNavy')
        for s in (-2.46,-.82,.82,2.46):
            quad([at(s-.78,-.80,.24),at(s+.78,-.80,.24),at(s+.78,-.80,2.5),at(s-.78,-.80,2.5)],'shelterGlass','stop')
        for z in (.24,.96,2.42):fitted(0,-.8,z,(6.60,.052,.07),'transitNavy')
        for z in (.87,1.36):fitted(0,-.75,z,(6.55,.026,.032),'stopIvory')
        for s in (-1.68,1.68):pole(s,-.28,.53,.076,'transitNavy')
        for d in (-.48,-.33,-.18):fitted(0,d,.50,(4.24,.096,.125),'transitNavy')
        for h in (.75,.92):fitted(0,-.58,h,(4.24,.12,.08),'transitNavy')
        for s in (-1.68,1.68):fitted(s,-.56,.66,(.06,.69,.07),'transitNavy')
        # Small paper schedule and blue/white two-sided pictogram sign.
        fitted(-2.44,-.71,1.62,(.70,.96,.08),'transitNavy')
        fitted(-2.44,-.655,1.62,(.594,.86,.036),'stopPaper')
        for j in range(7):fitted(-2.44,-.629,1.93-j*.095,(.50,.022,.018),'transitGlassDark')
        pole(-4.44,1.40,3.42,.054,'bridgePost')
        fitted(-4.44,1.40,3.07,(.125,.81,.69),'stopBlue')
        for f in (-1,1):
            def symbol(d,h,width,height,mat,thick):
                fitted(-4.44+f*(.032+thick),1.40+d,3.07+h,(.012,height,width),mat)
            symbol(0,.04,.57,.53,'stopIvory',.040)
            symbol(0,.04,.413,.225,'transitNavy',.052)
            for d in (-.13,0,.13):symbol(d,.084,.093,.083,'stopIvory',.064)
            for d in (-.132,.132):symbol(d,-.083,.07,.07,'transitNavy',.065)
        # Waste bin on the platform, away from the stair openings.
        q=loc+along*4.32+normal*.08;c=p3(q,height(*q)+.156)
        line(c,c+up*.74,.235,'transitNavy','stop',10)
        line(c+up*.73,c+up*.81,.254,'kioskCap','stop',10)
        line(c+up*.81,c+up*.82,.194,'charcoal','stop',10)
    # Finish the stationary original vehicle, preserving its existing scale and position.
    bus=detail_meta.get('bus')
    if bus:
        direction=-unit(np.asarray(bus['smoke_direction']))
        side_axis=np.cross(direction,up)
        center=np.array(bus['smoke_origin'])+direction*6.25-up*.68
        def bus_pt(x,z,y):return center+direction*x+side_axis*z+up*y
        def trim(x,z,y,sz,mat):cube(bus_pt(x,z,y),sz,mat,'bus','Bus trim',direction)
        # Recessed black surround, dark wiper blades, grille and paired mirrors.
        trim(6.018,0,2.14,(.044,1.57,2.48),'charcoal')
        trim(6.055,0,1.388,(.055,.083,2.48),'busRed')
        trim(6.047,0,.52,(.071,.11,2.49),'charcoal')
        trim(6.095,0,.590,(.026,.144,.51),'stopPaper')
        for h in (.805,.88,.955):trim(6.041,0,h,(.05,.033,.78),'bridgeEdge')
        for side in (-1,1):
            trim(6.077,side*1.094,.776,(.027,.239,.074),'gold')
            trim(6.035,side*1.155,2.10,(.045,.94,.045),'charcoal')
            line(bus_pt(6.073,side*.26,1.507),bus_pt(6.073,side*.83,1.914),.019,'charcoal','bus')
            line(bus_pt(6.083,side*.57,1.656),bus_pt(6.083,side*.92,2.10),.018,'charcoal','bus')
            line(bus_pt(5.96,side*1.23,2.73),bus_pt(6.05,side*1.505,2.66),.027,'charcoal','bus')
            trim(6.035,side*1.494,2.43,(.137,.451,.17),'charcoal')
            trim(5.961,side*1.494,2.43,(.024,.36,.13),'shelterGlass')
            trim(-.03,side*1.28,2.727,(11.87,.089,.056),'charcoal')
            for x in (-5.53,-2.16,1.37,5.50):trim(x,side*1.31,.741,(.108,.066,.028),'gold')
        trim(-.17,0,3.101,(5.04,.177,1.86),'bridgePale')
    detail_meta['transit_finish']={'platforms':2,'bridge_piers':pier_total,'ramp_ribs':len(ribs),
        'status':'Street View and ortho visual approximation, original geometry. Existing road and pedestrian alignments retained.'}
_finish_transit()
