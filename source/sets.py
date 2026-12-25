# Christmas Chaos miniature sets, by Janelle (@janelle, github.com/ghanemja), janelle.builds
# usage: sets.py <scene> <on 0|1> <out.png> <scale> <samples>
import sys
name,on,a,b,c=sys.argv[1],sys.argv[2]=='1',*sys.argv[3:6]
sys.argv=['x',a,b,c]
src=open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'grandma.py')).read()
exec(src[:src.index('# ground')])
DUSK=('#FFC39A','#5B9BD6'); sky=DUSK; expo=.85; lights=True; indoor=False; hz=None
R=random.Random(7)
def grp(objs,loc=(0,0,0),rot=(0,0,0),s=1):
    e=bpy.data.objects.new('g',None); S.collection.objects.link(e)
    for o in objs:
        if o.parent is None: o.parent=e
    e.location=loc; e.rotation_euler=rot; e.scale=(s,)*3 if not hasattr(s,'__len__') else s; return e
def smooth(o):
    for p in o.data.polygons:p.use_smooth=True
    return o
def box(p,s,m,bev=.03,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=p,rotation=rot); o=C.object; o.scale=s; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bev: d=o.modifiers.new('b','BEVEL'); d.width=max(bev,min(.09,.3*min(s))); d.segments=5; smooth(o)
    return put(o,m)
def cyl(p,r,h,m,rot=(0,0,0),bev=.02,n=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=h,location=p,rotation=rot); o=C.object
    if bev: d=o.modifiers.new('b','BEVEL'); d.width=bev; d.segments=3; d.limit_method='ANGLE'
    return put(o,m)
def torus(p,R_,r,m,rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R_,minor_radius=r,major_segments=64,minor_segments=16,location=p,rotation=rot); return put(smooth(C.object),m)
def area(p,t,size,e,c):
    d=bpy.data.lights.new('a','AREA'); d.size=size; d.energy=e; d.color=lin(c)[:3]; o=bpy.data.objects.new('a',d); S.collection.objects.link(o); o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
def point(p,e,c,r=.15):
    d=bpy.data.lights.new('p','POINT'); d.energy=e; d.color=lin(c)[:3]; d.shadow_soft_size=r; o=bpy.data.objects.new('p',d); S.collection.objects.link(o); o.location=p
FUR=mat('fur','#A9673A'); CREAM=mat('cream','#EFDDBF'); RED=mat('red','#C4141F'); WOOL=mat('wool','#FBF5EA'); DARK=mat('dark','#4A2A1A',bump=.5,scale_=25); BEAD=mat('bead','#0A0808',rough=.3,bump=0,sheen=0); GREEN=mat('green','#2C7A50')
GOLD2=mat('gold2','#D9A03A',bump=.5,scale_=40)
SNOW=mat('snow','#F7FAFF',rough=.9,bump=.5,scale_=22,sheen=0,sss=.35,var=.01); GOLD=mat('gold','#C8962E',rough=.4,bump=.05,sheen=0); GOLD.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.8
BRICK=mat('brick','#B5462F',bump=.5,scale_=14); WHITEP=mat('whitep','#F6F1E8',rough=.8,bump=.08,scale_=12,sheen=0,var=.03); GLOW=emit('glow','#FFB347',3); BOOT=mat('boot','#2A2320',rough=.6,bump=.2,scale_=30,sheen=.2)
def snowfield(f=lambda x,y:0,mounds=(),prints=(),n=420):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=n,y_subdivisions=n,size=24,location=(0,5,0)); g=put(C.object,SNOW)
    def h(x,y):
        z=.08*math.sin(x*.8+1)*math.cos(y*.7)+.04*math.sin(x*2.1+y)+f(x,y)
        for a,b,rx,ry,hh in mounds: z+=hh*math.exp(-((((x-a)/rx)**2+((y-b)/ry)**2)*1.15)**1.5)
        if y>3: z+=.12*(y-3)
        return z
    for v in g.data.vertices:
        x,y=v.co.x,v.co.y+5; v.co.z=h(x,y)
        if -2.2<y<2.5:
            for a,b in prints:
                d=((x-a)/.07)**2+((y-b)/.10)**2
                if d<4: v.co.z-=.15*math.exp(-d)
    smooth(g); return h
def flakes(n=70):
    for _ in range(n): put(ball((R.uniform(-3.4,3.4),R.uniform(-2,4),R.uniform(1.2,5)),R.uniform(.014,.03)),WOOL)
def tree(x,y,s,z=0,frost=900,loc=True):
    t=rod((x,y,z-.1),(x,y,z+.3*s),.07*s,.06*s); put(t,DARK)
    bpy.ops.mesh.primitive_cone_add(vertices=40,radius1=.34*s,radius2=.02,depth=2.0*s,location=(x,y,z+1.25*s)); o=C.object
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=5); bpy.ops.object.mode_set(mode='OBJECT')
    put(o,GREEN); o.data.materials.append(WOOL); fuzz(o,9000,.26*s,.006,rnd=.35)
    if frost: fuzz(o,frost,.275*s,.007,slot=2,rnd=.2)
    return [t,o]
def house(x,y,s,col,z=0,lit=True,rot=0):
    w=mat('w'+col+str(x),col,scale_=8); L=[box((0,0,.6),(1.7,1.2,1.5),w,0)]
    me=bpy.data.meshes.new('g'); a=.85; me.from_pydata([(-a,-.6,0),(a,-.6,0),(0,-.6,.78),(-a,.6,0),(a,.6,0),(0,.6,.78)],[],[(0,1,2),(3,5,4),(0,3,4,1),(1,4,5,2),(0,2,5,3)]); o=bpy.data.objects.new('g',me); S.collection.objects.link(o); o.location=(0,0,1.34); me.materials.append(w); L.append(o)
    for k in(1,-1): L.append(box((k*.5,0,1.80),(1.55,1.6,.17),SNOW,.07,(0,k*.74,0)))
    g=GLOW if lit else mat('off'+str(x),'#2B3A4C',rough=.4,bump=0,sheen=0)
    for q in(-.42,.42): L.append(box((q,-.61,.75),(.34,.04,.42),g,0)); L.append(box((q,-.63,.75),(.03,.04,.42),WHITEP,0)); L.append(box((q,-.63,.75),(.34,.04,.03),WHITEP,0)); L.append(box((q,-.65,.52),(.42,.09,.05),SNOW,.02))
    L.append(cyl((0,-.61,1.62),.15,.05,g,(math.pi/2,0,0),0))
    return grp(L,(x,y,z),(0,0,rot),s)
RIB=GOLD2
def bow(p,s,m,rot=(0,0,0)):
    m=RIB if m is GOLD else m
    L=[]
    for k in(1,-1):
        L.append(tubec([(0,0,0),(k*.22,-.03,.17),(k*.42,0,.12),(k*.36,.02,-.05),(0,0,0)],.055,m)); L.append(tubec([(0,-.01,0),(k*.13,-.04,-.17),(k*.24,-.02,-.36)],.045,m))
    L.append(put(ball((0,-.03,0),.09),m)); 
    for o in L: 
        if o.type=='CURVE': o.scale=(1,1.6,1)
    return grp(L,p,rot,s)
def gift(p,s,m,rib,rot=0):
    rib=RIB if rib is GOLD else rib; x,y,z=s; return grp([box((0,0,z/2),s,m,.02),box((0,0,z/2),(x*.16,y*1.02,z*1.02),rib,.01),box((0,0,z/2),(x*1.02,y*.16,z*1.02),rib,.01),bow((0,0,z+.03),min(x,y)*.95,rib)],p,(0,0,rot))
def room(col,floorc='#EFE6D8',trim=True):
    global indoor; indoor=True
    W=mat('wall',col,rough=1,bump=.7,scale_=38,sheen=.6,var=.10); box((0,3.25,2.5),(9,.2,6.5),W,0)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=60,y_subdivisions=40,size=1,location=(0,3.13,2.4),rotation=(math.pi/2,0,0)); w=C.object; w.scale=(7.4,5.2,1); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); put(w,W); fuzz(w,60000,.07,.005,rnd=.7)
    TR=mat('trim','#F3EADB',bump=.7,scale_=40); box((0,3.0,.2),(9,.2,.42),TR,.09)
    F=mat('floor',floorc,rough=1,bump=.7,scale_=34,sheen=.5,var=.05); bpy.ops.mesh.primitive_grid_add(x_subdivisions=80,y_subdivisions=80,size=1,location=(0,-1,0)); f=C.object; f.scale=(10,8.6,1); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); put(f,F); fuzz(f,60000,.045,.005,rnd=.6)
def hang(kind):
    TH=WOOL
    for k,(x,z) in enumerate(((-2.25,2.75),(-1.45,3.0),(-.6,2.8),(.6,2.95),(1.45,2.72),(2.25,3.0))):
        tubec([(x,2.8,z),(x,2.8,3.6)],.008,TH)
        if kind=='stars':
            P=[]
            for i in range(5): q=math.pi/2+i*math.pi*.4; P.append(rod((x,2.75,z),(x+.2*math.cos(q),2.75,z+.2*math.sin(q)),.085,.03))
            o=put(fuse(P,.02,4),[GOLD2,WOOL,RED][k%3]); fuzz(o,2500,.03)
        elif kind=='poms': o=put(ball((x,2.75,z),.15),[RED,WOOL,GREEN][k%3]); fuzz(o,4000,.05)
        else:
            P=[rod((x-.17*math.cos(q),2.75,z-.17*math.sin(q)),(x+.17*math.cos(q),2.75,z+.17*math.sin(q)),.035,.035) for q in (math.pi/6,math.pi/2,math.pi*5/6)]
            o=put(fuse(P,.016,3),WOOL); fuzz(o,2500,.025)
def garland(z=3.15,y=2.95,sag=.35,w=5.6,n=3):
    for k in range(n):
        x0=-w/2+k*w/n; x1=x0+w/n; pts=[(x0+(x1-x0)*t/8,y,z-sag*4*(t/8)*(1-t/8)) for t in range(9)]
        cu=tubec(pts,.05,GREEN); C.view_layer.objects.active=cu; bpy.ops.object.select_all(action='DESELECT'); cu.select_set(True); bpy.ops.object.convert(target='MESH'); fuzz(C.object,2600,.13,.005)
        for t in (2,4,6): put(ball((pts[t][0],y-.13,pts[t][2]-.05),.075),[RED,GOLD,WOOL][(k+t//2)%3])
def rug(col,rx=2.3,ry=1.1,y=.4):
    o=cyl((0,y,.02),1,.05,mat('rug',col,bump=.6,scale_=30),bev=0); o.scale=(rx,ry,1); fuzz(o,16000,.05,.005)
    return o
def bobble(p,r,m,cap=True):
    L=[put(ball((0,0,0),r),m)]; fuzz(L[0],1500,.02)
    if cap: L+=[cyl((0,0,r*1.02),r*.28,r*.3,GOLD),torus((0,0,r*1.3),r*.16,r*.05,GOLD,(math.pi/2,0,0))]
    return grp(L,p,(R.uniform(-.2,.2),R.uniform(-.2,.2),0))
def crumb(cx,cy,n,m,sp=.35,r=.035):
    for _ in range(n): put(ball((cx+R.gauss(0,sp),cy+R.gauss(0,sp*.6),.03),(R.uniform(.5,1.2)*r,R.uniform(.5,1.2)*r,r*.7)),m)
def confetti(n=70,z0=.6,z1=3.1):
    ms=[RED,GOLD,GREEN,mat('cb','#2C7BE5'),mat('cp','#E46AA5')]
    for k in range(n): box((R.uniform(-2.5,2.5),R.uniform(-1.4,1.6),R.uniform(z0,z1)),(.07,.012,.035),ms[k%5],0,(R.random()*6,R.random()*6,R.random()*6))
def shades(p,s=1,rot=(0,0,0)):   # sunglasses facing -y
    m=mat('sh','#14161C',rough=.35,bump=0,sheen=0); return grp([box((k*.2,0,0),(.32,.05,.22),m,.06) for k in(1,-1)]+[box((0,0,.06),(.2,.04,.05),m,.01)]+[tubec([(k*.35,0,.05),(k*.4,.25,.05),(k*.38,.42,0)],.02,m) for k in(1,-1)],p,rot,s)

# ---- the sets
def dog():
    global sky
    h=snowfield(); tree(-2.35,2.6,1.15,h(-2.35,2.6)); tree(-1.75,4.4,1.3,h(-1.75,4.4)); tree(-3.4,4.2,1.4,h(-3.4,4.2))
    B2=mat('mort','#D9C3AE',scale_=10); box((1.35,1.0,1.6),(3.5,.3,3.6),B2,0)
    for r in range(17):
        for k in range(8):
            x=-.36+k*.47+(.235 if r%2 else 0)
            if -.42<x<3.2 and not(-.02<x-.26<1.95 and .95<r*.2+.1<2.5): box((x,.84,r*.2+.1),(.45,.1,.18),BRICK,.025)
    for k in range(16): put(ball((-.55+k*.25,.62,3.1+.05*math.sin(k*2)),(.22,.35,.17+.04*math.sin(k*3))),SNOW)
    wx,wz=1.13,1.72
    box((wx,1.1,wz),(1.8,.05,1.45),emit('in','#D9379A' if on else '#FF9A38',.9 if on else .8),0)
    for q in(-.93,.93): box((wx+q,.74,wz),(.13,.2,1.62),WHITEP,.02)
    for q in(-.76,.76): box((wx,.74,wz+q),(1.98,.2,.13),WHITEP,.02)
    box((wx,.66,wz-.86),(2.2,.42,.1),WHITEP,.02); put(ball((wx,.6,wz-.79),(1.08,.2,.09)),SNOW)
    G=mat('gold','#D9A25A'); 
    hd=[ball((0,0,0),(.42,.36,.4)),ball((0,-.25,-.13),(.22,.2,.17))]+[ball((R.uniform(-.3,.3),R.uniform(-.2,.15),.3+R.uniform(-.05,.09)),.13) for _ in range(14)]
    H=put(fuse(hd,.025,4),G); fuzz(H,15000,.07); L=[H]
    for k in(1,-1):
        e=put(fuse([ball((k*.42,.02,-.02),(.13,.1,.22)),ball((k*.45,.0,-.2),(.14,.11,.18)),ball((k*.40,.02,.12),(.12,.1,.12))],.025,4),mat('ear','#BF8038')); fuzz(e,5000,.09); L.append(e)
        if not on: L.append(put(ball((k*.16,-.335,.08),.058),BEAD)); L.append(put(ball((k*.16-.02,-.385,.105),.014),emit('w','#fff',1) if 0 else emit('w','#FFFFFF',1))); L.append(tubec([(k*.09,-.35,.215),(k*.16,-.36,.20),(k*.24,-.32,.14)],.016,DARK))
    m=put(ball((0,-.36,-.17),(.17,.12,.12)),CREAM); fuzz(m,3000,.03); L+=[m,put(ball((0,-.485,-.12),(.065,.05,.05)),BEAD)]
    if on: L+=[shades((0,-.37,.1),.92)]; hat=put(rod((0,-.02,.38),(.05,0,.95),.2,.01),mat('hat','#2C7BE5')); L+=[hat,put(ball((.05,0,.96),.07),WOOL)]; fuzz(L[-1],1500,.05); L.append(tubec([(-.1,-.47,-.24),(0,-.5,-.29),(.12,-.46,-.21)],.014,DARK))
    grp(L,(wx,.72,wz+(-.02 if on else -.08)),(0,.10 if on else -.08,-.25 if not on else 0),1.25)
    for k in(1,-1):
        p=put(ball((wx+k*.5,.56,wz-.7),(.17,.2,.12)),G); fuzz(p,4000,.05)
    if on:
        point((wx,.9,wz+.5),30,'#FF5BC0')
        CB=mat('card','#D8AE74',rough=.95,bump=.2); PR=mat('pr','#C4141F',bump=.1)
        for k in range(6): z=h(-1.35,-.1)+.05+k*.17; a=R.uniform(-.22,.22); box((-1.35+R.uniform(-.06,.06),-.1,z),(1.05,1.0,.15),CB,.015,(0,0,a)); box((-1.35+R.uniform(-.03,.03),-.61,z),(.42,.02,.07),PR,0,(0,0,a))
        PZ=[put(rod((0,0,0),(0,0,.05),.4,.4),mat('cr','#C98A3E')),cyl((0,0,.045),.35,.04,mat('ch','#F4BE4A',rough=.7))]+[cyl((.2*math.cos(q),.2*math.sin(q),.07),.075,.02,RED) for q in(0,1.3,2.6,3.9,5.1)]
        grp(PZ,(-1.35,-.15,h(-1.35,-.1)+1.13),(.35,0,0),1.05); confetti(50)
    else:
        P=mat('plane','#F6F4F0',rough=.6,bump=.05,sheen=0); BL=mat('pb','#C4141F',rough=.6,bump=.05,sheen=0)
        f=put(fuse([ball((0,0,0),(.62,.13,.14)),ball((-.45,0,.05),(.2,.08,.1))],.02,3),P)
        grp([f,box((.05,0,-.02),(.24,1.35,.03),P,.012,(0,0,.0)),box((-.55,0,.2),(.17,.03,.3),BL,.012,(0,-.35,0)),box((-.55,0,.09),(.14,.5,.025),BL,.01)]+[put(ball((.35-.13*k,-.115,.045),.028),BEAD) for k in range(6)],(-1.45,1.2,2.62),(.25,-.28,.0),1.0)
        SU=mat('suit','#2E6F8E',rough=.8,bump=.2); z=h(-1.2,-.1)
        grp([box((0,0,.33),(.72,.3,.52),SU,.06),box((-.2,0,.33),(.07,.32,.54),DARK,.01),box((.2,0,.33),(.07,.32,.54),DARK,.01),tubec([(-.12,0,.6),(-.1,0,.7),(.1,0,.7),(.12,0,.6)],.025,DARK)],(-1.3,-.1,z-.03),(0,-.10,.25),1.15)
    flakes(45)
def santa():
    h=snowfield(lambda x,y: -.0*x,mounds=[(0,.3,3.2,1.6,.35)]); tree(-2.3,2.8,.9,.1); tree(2.45,3.0,.8 if on else 1.0,.1); tree(3.1,4.2,1.2,.2); tree(-3.2,4.4,1.2,.2)
    box((0,.35,.72),(1.38,1.0,1.34),mat('mort','#D9C3AE',scale_=10),0)
    for r in range(6):
        for k in range(-3,4):
            x=k*.36+(.18 if r%2 else 0)
            if abs(x)<.72: box((x,-.2,.2+r*.19),(.34,.14,.17),BRICK,.025)
        for k in(-.72,.72): box((k,.3,.2+r*.19),(.12,1.0,.17),BRICK,.025)
    top=1.4; box((0,.3,top),(1.7,1.3,.16),BRICK,.03)
    s=put(fuse([ball((math.cos(q)*.72,.3+math.sin(q)*.52,top+.13),(.27,.25,.15+.04*math.sin(q*3))) for q in [i*math.pi/7 for i in range(14)]],.03,6),SNOW)
    for k,lean in((-1,-.16),(1,.2)):
        sock=on and k==1; L=[]
        t=put(rod((0,0,-.3),(0,0,.62),.27,.2),RED); smooth(t); fuzz(t,9000,.035); L.append(t)
        q=torus((0,0,.6),.18,.085,WOOL); fuzz(q,6000,.05); L.append(q)
        if sock:
            SK=mat('sk','#F4E9D8',bump=.6,scale_=40); stripes(SK,'#1F6B4C',5.2)
            f=put(fuse([rod((0,0,.5),(0,0,.95),.13,.13),ball((0,0,1.0),(.15,.14,.15)),ball((.2,0,1.05),(.24,.14,.12)),ball((.38,0,1.04),(.14,.13,.11))],.025,5),SK); fuzz(f,5000,.02,.003); L.append(f)
            for j in range(1): b=put(ball((.53,-.03,1.05),(.06,.07,.06)),mat('toe','#EFB595',sheen=.1,bump=.1)); L.append(b)
        else: L+=boot()
        grp(L,(k*.37,.3,1.5),(0,lean,0 if k==1 else math.pi) if 0 else (Euler((0,lean,0)).to_matrix()@Euler((0,0,0 if k==1 else math.pi)).to_matrix()).to_euler(),1.22)
    if on:
        grp(boot(),(1.2,-.2,1.6),(.2,.75,-.15),1.1)
        for q in((1.05,2.62,.5),(1.2,2.75,.4)): pass
    # sack of presents on the roof
    SA=mat('sack','#8C6239',bump=.6,scale_=30); s=put(fuse([ball((-1.75,-.05,.62),(.48,.42,.5)),ball((-1.72,-.05,1.02),(.27,.25,.2)),ball((-1.72,-.05,1.2),(.32,.3,.1))],.03,6),SA); torus((-1.72,-.05,1.06),.25,.035,RED)
    gift((-1.85,-.05,1.2),(.28,.25,.3),mat('g1','#2C7A50'),GOLD,.3); gift((-1.52,.05,1.2),(.22,.22,.24),RED,WOOL,-.4)
    flakes()
def boot():
    L=[]; b=put(fuse([rod((0,0,.55),(0,0,.95),.19,.17),ball((0,0,1.0),(.2,.19,.2)),ball((.22,0,1.05),(.26,.18,.16)),ball((.42,0,1.04),(.19,.18,.16))],.025,5),BOOT); L.append(b)
    L.append(put(fuse([ball((.02,0,1.2),(.2,.17,.05)),ball((.36,0,1.2),(.26,.19,.045))],.02,3),mat('sole','#5A4632',bump=.3))); q=torus((0,0,.6),.175,.08,WOOL); fuzz(q,5000,.045); L.append(q); L.append(torus((0,0,.82),.183,.02,GOLD)); return L
CATM=None
def catparts(face=False):
    M=mat('cat','#4C5260'); M2=mat('cat2','#8D94A5'); L=[]
    hd=put(fuse([ball((0,0,0),(.34,.29,.29)),ball((.12,-.17,-.08),(.12,.12,.09)),ball((-.12,-.17,-.08),(.12,.12,.09)),rod((.2,0,.18),(.27,0,.47),.13,.02),rod((-.2,0,.18),(-.27,0,.47),.13,.02)],.02,4),M); fuzz(hd,11000,.04); L.append(hd)
    EY=mat('ey','#F2C230',rough=.3,bump=0,sheen=0)
    for k in(1,-1): L+=[put(ball((k*.135,-.245,.045),(.075,.05,.07)),EY),put(ball((k*.135,-.29,.045),(.016,.014,.055)),BEAD)]; L+=[tubec([(k*.1,-.28,-.07),(k*.35,-.33,-.05+.05*j)],.005,WOOL) for j in(-1,0,1)]; q=box((k*.135,-.27,.115),(.2,.08,.05),M,.02,(0,k*.12,0)); L.append(q)
    L+=[put(ball((0,-.30,-.04),(.035,.025,.025)),mat('pk','#E58CA0')),tubec([(-.09,-.29,-.12),(-.04,-.305,-.14),(0,-.305,-.1),(.04,-.305,-.14),(.09,-.29,-.12)],.008,BEAD)]
    if face: return L
    b=put(fuse([ball((0,.12,-.62),(.36,.36,.44)),ball((0,.02,-.35),(.25,.25,.28)),ball((.16,-.18,-.93),(.1,.14,.09)),ball((-.16,-.18,-.93),(.1,.14,.09)),rod((.13,-.12,-.5),(.15,-.17,-.92),.1,.08),rod((-.13,-.12,-.5),(-.15,-.17,-.92),.1,.08)],.025,6),M); fuzz(b,14000,.045); L.append(b)
    c=put(ball((0,-.2,-.42),(.16,.09,.2)),M2); fuzz(c,2500,.05); L.append(c)
    t=tubec([(.25,.3,-.9),(.6,.25,-.85),(.78,.2,-.5),(.68,.2,-.2)],.075,M); L.append(t); return L
def xtree(s=1.42,hole=False):
    L=tree(0,0,s,0,250); cols=[RED,GOLD,mat('ob','#2C6FB5'),WOOL,mat('op','#D6699A')]
    k=0
    for z,n in((.55,7),(.95,6),(1.35,6),(1.75,5),(2.1,4),(2.45,3)):
        r=(.34*(1-(z/s-.25)/2)+.17)*s
        for i in range(n):
            q=-math.pi/2+(i-(n-1)/2)*(2.6/n)+.2*math.sin(z*9); k+=1
            if hole and abs(z-1.5)<.35 and abs(math.cos(q))<.75: continue
            L.append(bobble((r*math.cos(q),r*math.sin(q),z*s/1.42),.1,cols[k%5]))
    bpy.ops.mesh.primitive_circle_add(vertices=10,radius=.3,fill_type='NGON'); st=C.object
    for i,v in enumerate(st.data.vertices):
        if i%2: v.co*=.45
    so=st.modifiers.new('s','SOLIDIFY'); so.thickness=.09; bv=st.modifiers.new('b','BEVEL'); bv.width=.02; put(st,GOLD); st.rotation_euler=(math.pi/2,0,0); st.location=(0,-.02,2.36*s); L.append(st); return L
def cat():
    room('#DDAE5C'); garland(); rug('#B8322E')
    if on:
        grp(xtree(1.4),(-1.72,.75,.62),(0,math.radians(83),0)); grp(catparts(),(.0,.45,2.12),(0,0,-.12),1.0)
        for p in((-.9,-.95),(-1.9,-.75),(.5,-1.05),(1.35,-.8),(2.0,-.9)): bobble((p[0],p[1]+.35,.13),.11,[RED,GOLD,WOOL][int(p[0]*3)%3])
        gift((2.1,1.3,.05),(.6,.5,.45),mat('g1','#2C6FB5'),WOOL,.5)
    else:
        grp(xtree(1.24,True),(0,.7,.05)); grp(catparts(True),(0,.2,1.32),(0,0,.1),.92); t=tubec([(.35,.15,1.0),(.62,-.05,.85),(.72,-.1,.5),(.62,-.12,.32)],.07,mat('ct','#4C5260')); 
        gift((-1.35,.2,.05),(.7,.55,.55),mat('g1','#2C6FB5'),WOOL,.3); gift((1.4,.3,.05),(.62,.6,.75),RED,GOLD,-.35); gift((-1.75,.95,.05),(.5,.5,.9),mat('g2','#2C7A50'),GOLD,-.2); gift((1.0,-.2,.05),(.5,.4,.28),WOOL,RED,.25)
def bulbs():
    global sky,expo; sky=('#F7A98A','#3F5FA8'); h=snowfield(); lit=not on
    for x,y,s,c in((-1.75,1.6,.72,'#B5462F'),(-.65,2.5,.7,'#D9A441'),(.5,1.7,.68,'#3F7E86'),(1.75,2.2,.78,'#C96A4A')): house(x,y,s,c,h(x,y),lit,R.uniform(-.15,.15))
    for x,y,s in((-2.6,2.9,.8),(-1.2,3.3,.8),(1.15,3.4,.8),(2.65,3.0,.9),(-.1,1.1,.42),(1.12,1.0,.45),(-2.45,.7,.5),(2.45,.9,.5)): tree(x,y,s,h(x,y))
    zf=lambda x:2.62+.085*x*x
    W=mat('wire','#1E4632',rough=.6); tubec([(x/2,-1.2,zf(x/2)) for x in range(-7,8)],.028,W)
    cols=['#C4141F','#2C7A50','#F2A51E','#2C6FB5','#D6699A']
    for i,x in enumerate((-1.62,-.81,0,.81,1.62)):
        shine=on and i==2; m=emit('b%d'%i,'#FF9F1C',3) if shine else mat('b%d'%i,cols[i],rough=.45,bump=.03,sheen=0,var=.05)
        if not shine: [q for q in m.node_tree.nodes if q.type=='HUE_SAT'][0].inputs['Saturation'].default_value=.95; [q for q in m.node_tree.nodes if q.type=='MAP_RANGE'][0].inputs['To Min'].default_value=.42; [q for q in m.node_tree.nodes if q.type=='MAP_RANGE'][0].inputs['To Max'].default_value=.5
        o=put(fuse([ball((0,0,-.33),(.2,.2,.24)),rod((0,0,-.33),(0,0,-.75),.185,.03)],.015,3),m); L=[o,cyl((0,0,-.08),.13,.2,W)]
        L+=[torus((0,0,-.13+.05*j),.132,.014,W) for j in range(3)]
        grp(L,(x,-1.2,zf(x)+.0),(0,R.uniform(-.16,.16),0),1.12)
        if shine: point((x,-1.2,zf(x)-.45),160,'#FFB347',.25)
    if on: expo=.75
    flakes()
def fireplace(x):
    box((x,2.0,1.15),(2.2,.8,2.3),mat('mort','#D9C3AE',scale_=10),0)
    for r in range(12):
        for k in range(-3,4):
            X=k*.36+(.18 if r%2 else 0); z=.1+r*.19
            if abs(X)<1.08 and not(abs(X)<.68 and z<1.35): box((x+X,1.58,z),(.34,.12,.17),BRICK,.025)
    box((x,1.62,.68),(1.34,.1,1.35),mat('soot','#1D1412',bump=.4),0)
    box((x,1.45,2.36),(2.6,.75,.16),mat('mantel','#7A4A25',bump=.5,scale_=9),.03); box((x,1.35,.05),(2.5,.7,.12),mat('hearth','#8F8378',bump=.4),.03)
    for a in(.35,-.35): q=cyl((x+a*.4,1.4,.2),.085,.95,DARK,(math.pi/2,0,math.pi/2+a),.02)
    for i,(dx,s) in enumerate(((-.32,.7),(0,1.05),(.3,.8),(-.15,.55),(.17,.6))):
        f=put(fuse([ball((0,0,.22),(.17,.09,.22)),rod((0,0,.25),(.04*(-1)**i,0,.72),.13,.01)],.02,4),emit('f%d'%i,'#FF7A1F' if i<3 else '#FFD25A',2 if i<3 else 3.2)); f.scale=(s,)*3; f.location=(x+dx,1.42-.05*(i>2),.24)
    point((x,1.0,.7),70,'#FF9A45',.3)
    for dx,m in((-.75,RED),(.75,mat('st','#2C7A50'))):
        s=put(fuse([rod((0,0,0),(0,0,-.5),.14,.14),ball((0,0,-.55),(.16,.12,.15)),ball((.15,0,-.6),(.2,.12,.12))],.025,4),m); fuzz(s,3500,.025); q=torus((0,0,0),.12,.07,WOOL); fuzz(q,2500,.04); grp([s,q],(x+dx,1.0,2.18))
def tophat(): m=mat('hatb','#2B2E38',bump=.3); L=[cyl((0,0,.0),.42,.05,m),cyl((0,0,.27),.27,.52,m,bev=.03),cyl((0,0,.09),.278,.1,RED)]; fuzz(L[1],5000,.018); return L
def snowman():
    room('#CF9080'); fireplace(.98); garland(3.2,2.9,.3); CA=mat('carrot','#E8781E',bump=.3); CO=mat('coal','#1C1D22',bump=.8,scale_=12)
    WA=mat('water','#8FC0DE',bump=.5,scale_=40)
    if on:
        p=put(fuse([ball((-.95,-.15,.0),(1.15,.62,.06)),ball((-.2,-.45,0),(.75,.42,.055)),ball((-1.75,.2,0),(.5,.32,.055)),ball((.5,-.1,0),(.3,.16,.05))],.022,5),WA); p.location.z+=.06
        s=put(fuse([ball((-1.2,.05,.08),(.45,.32,.18)),ball((-.95,.05,.12),(.3,.25,.2))],.03,5),SNOW)
        grp(tophat(),(-1.08,.0,.42),(.12,-.22,0),1.05); grp([put(rod((0,0,0),(.5,0,0),.075,.012),CA)],(-.5,-.45,.17),(0,.06,-.4))
        for q in((-.95,-.6),(-.72,-.68),(-1.5,-.5),(-1.35,-.62),(-.05,-.5)): put(ball((q[0],q[1],.13),(.06,.06,.05)),CO)
        sc=tubec([(-2.1,-.15,.14),(-1.7,-.42,.16),(-1.35,-.3,.17),(-1.0,-.42,.16)],.11,RED); sc.scale=(1,1,.7)
        tubec([(-.1,.1,.12),(.25,-.05,.16),(.6,0,.13)],.03,DARK); tubec([(.25,-.05,.16),(.42,.12,.2)],.02,DARK); tubec([(-2.2,.4,.12),(-1.85,.35,.17),(-1.6,.5,.14)],.03,DARK)
    else:
        for z,r in((.5,.62),(1.27,.46),(1.86,.34)): put(ball((-1.05,.1,z),(r,r,r*.93)),SNOW)
        L=[put(rod((0,0,0),(.5,0,.0),.075,.012),CA)]; grp(L,(-1.0,-.2,1.86),(0,0,-1.1))
        for k in(-1,1): tubec([(-1.05+k*.13-.045,-.225,1.97),(-1.05+k*.13,-.245,2.0),(-1.05+k*.13+.045,-.225,1.97)],.016,CO)
        for i in range(7): a=-.9+i*.3; put(ball((-1.05+.19*math.sin(a),-.215,1.72+.06*(1-math.cos(a))*1.6),.022),CO)
        for z,y in((1.42,-.34),(1.22,-.355),(1.02,-.36)): put(ball((-1.05,y,z),.045),CO)
        for j in range(2): t=torus((-1.05,.1,1.6+.08*j),.30-.02*j,.075,RED); fuzz(t,3500,.03)
        tubec([(-.86,-.2,1.58),(-.8,-.38,1.3),(-.82,-.42,1.02)],.085,RED)
        tubec([(-1.45,.05,1.35),(-1.85,-.05,1.62),(-2.15,-.1,1.95)],.035,DARK); tubec([(-1.85,-.05,1.62),(-2.12,-.1,1.62)],.022,DARK)
        tubec([(-.65,.05,1.35),(-.2,.1,1.42),(.15,.3,1.62)],.035,DARK); tubec([(-.2,.1,1.42),(.12,.1,1.36)],.022,DARK)
        grp(tophat(),(-1.05,.1,2.13),(0,-.12,0),.88)
        for x,z,s in((-.62,1.1,.05),(-.72,1.78,.04),(-.5,.62,.055),(-1.38,.9,.045)): d=put(fuse([ball((0,0,0),1.0),rod((0,0,.4),(0,0,2.2),.75,.05)],.12,3),WA); d.scale=(s,)*3; d.location=(x,-.4,z)
        p=put(ball((-1.0,-.1,.05),(.95,.62,.03)),WA)
def ginger():
    room('#9DB892'); hang('poms'); CK=mat('cookie','#B8702F',bump=.45,scale_=26,var=.1); IC=mat('icing','#FFFDF8',rough=.55,bump=.03,sheen=0,var=.01); IN=mat('crumbm','#DDA766',bump=.8,scale_=18)
    box((-1.95,2.4,.75),(1.0,.8,1.5),mat('cab','#EDE3D2',rough=.7,bump=.05),.03); tree(-1.95,2.4,.72,1.5)
    P=[ball((0,0,2.3),(.56,.5,.52)),rod((0,0,1.85),(0,0,1.15),.42,.46),rod((-.2,0,1.62),(-.98,0,1.42 if on else 1.72),.25,.23),ball((-.98,0,1.42 if on else 1.72),.23),rod((.2,0,1.62),(1.0,0,1.68),.25,.23),ball((1.0,0,1.68),.23)]
    if on: P+=[rod((-.2,0,1.2),(-.28,0,.86),.27,.27),rod((.2,0,1.2),(.28,0,.9),.27,.27)]
    else: P+=[rod((-.2,0,1.2),(-.42,0,.3),.27,.24),ball((-.42,0,.28),.245),rod((.2,0,1.2),(.32,0,.78),.27,.27)]
    o=fuse(P,.028,6)
    for v in o.data.vertices: v.co.y*=.42 if abs(v.co.y)<.6 else .42
    bites=[(.32,.62),(.12,.66),(.52,.72)]+([(-.32,.68),(-.12,.7),(-.52,.8),(0,.66)] if on else [])
    for x,z in bites:
        bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=.13,depth=1.4,location=(x,0,z),rotation=(math.pi/2,0,0)); c=C.object; m=o.modifiers.new('b','BOOLEAN'); m.object=c; m.operation='DIFFERENCE'; C.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='b'); bpy.data.objects.remove(c)
    put(o,CK); y=-.215; L=[o]
    def ice(p,r=.026): L.append(tubec([(a,yy,b) for a,yy,b in p],r,IC))
    ice([(.4*math.cos(t)*1.02,y+.03,2.3+.38*math.sin(t)) for t in [i*math.pi*2/18 for i in range(19)]])
    az=1.42 if on else 1.72
    ice([(-.98+dx,-.1,az+dz) for dx,dz in((.16,.17),(.13,.08),(.18,0),(.13,-.08),(.17,-.17))]); ice([(1.0-dx,-.1,1.68+dz) for dx,dz in((.16,.17),(.13,.08),(.18,0),(.13,-.08),(.17,-.17))])
    if not on: ice([(-.60,-.11,.52),(-.5,-.115,.46),(-.42,-.12,.52),(-.32,-.115,.44),(-.2,-.11,.49)])
    for k in(1,-1):
        L.append(put(ball((k*.17,y-.02,2.38),(.075,.04,.085)),IC)); L.append(put(ball((k*.17+(.0 if on else .02),y-.055,2.37 if on else 2.35),(.04,.025,.045)),BEAD)); ice([(k*.27,y,2.5),(k*.17,y-.01,2.56 if not on else 2.55),(k*.08,y-.01,2.60)],.018)
    if on: ice([(-.16,y,2.08),(-.08,y-.01,2.15),(.08,y-.01,2.15),(.16,y,2.08)],.022)
    else: L.append(torus((0,y+.0,2.12),.065,.022,IC,(math.pi/2,0,0)))
    for z,m in((1.72,RED),(1.45,mat('gb','#2C7A50'))): L.append(put(ball((0,y-.0,z),(.09,.06,.09)),m))
    grp(L,(0,.1,-.93 if on else 0),(-.12 if on else -.04,.05 if on else .06,.12),1.0)
    if not on:
        CN=mat('cane','#FBF5EA',rough=.5,bump=.03,sheen=0); n=CN.node_tree.nodes; l=CN.node_tree.links; hs=[q for q in n if q.type=='HUE_SAT'][0]; tc=n.new('ShaderNodeTexCoord'); wv=n.new('ShaderNodeTexWave'); wv.bands_direction='DIAGONAL'; wv.inputs['Scale'].default_value=1.7; gt=n.new('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=.55; mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=lin('#FBF5EA'); mx.inputs[7].default_value=lin('#C4141F'); l.new(tc.outputs['Object'],wv.inputs[0]); l.new(wv.outputs['Fac'],gt.inputs[0]); l.new(gt.outputs[0],mx.inputs[0]); l.new(mx.outputs[2],hs.inputs['Color'])
        tubec([(1.28,-.18,.03),(1.2,-.18,.8),(1.12,-.18,1.42),(1.02,-.18,1.62),(.86,-.18,1.6),(.8,-.18,1.42)],.08,CN)
    crumb(.35 if not on else 0,-.55,16 if not on else 34,IN,.3 if not on else .55)
    # the glass of milk
    X=1.85; Y=.45 if not on else -.05; MG=mat('mug','#5E84B5',bump=.6,scale_=40); cyl((X,Y,.42),.37,.8,MG,bev=.05); torus((X,Y,.82),.33,.05,MG); torus((X+.42,Y,.45),.2,.055,MG,(math.pi/2,0,0)); cyl((X,Y,.83),.31,.05,WOOL)
    if on: q=put(fuse([rod((0,0,0),(0,0,.62),.17,.2),ball((0,0,0),.18)],.025,4),CK); q.scale=(1,.45,1); q.location=(X-.02,-.07,.78); q.rotation_euler=(0,.3,0)
def paper(m,p,s,seed,rot):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=14,y_subdivisions=14,size=1); o=C.object; r=random.Random(seed)
    for v in o.data.vertices: v.co.z=r.uniform(-.09,.09)+.35*(v.co.x**2)*r.choice((1,1,1.4)); v.co.x+=r.uniform(-.03,.03); v.co.y+=r.uniform(-.03,.03)
    put(o,m); o.scale=(s,s,s); o.location=p; o.rotation_euler=rot; so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.008; return o
def bike():
    room('#8FA9CB'); hang('flakes'); rug('#F1E7D6'); PA=mat('paper','#C4141F',rough=.6,bump=.15,scale_=9,sheen=0,var=.08)
    n=PA.node_tree.nodes; l=PA.node_tree.links; hs=[q for q in n if q.type=='HUE_SAT'][0]; tc=n.new('ShaderNodeTexCoord'); vo=n.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=5.5; vo.inputs['Randomness'].default_value=.25; lt=n.new('ShaderNodeMath'); lt.operation='LESS_THAN'; lt.inputs[1].default_value=.27; mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=lin('#C4141F'); mx.inputs[7].default_value=lin('#FBF5EA'); 
    if on: l.new(tc.outputs['Object'],vo.inputs[0])
    else:
        vo.voronoi_dimensions='2D'; mp=n.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(math.pi/2,0,0); l.new(tc.outputs['Object'],mp.inputs[0]); l.new(mp.outputs[0],vo.inputs[0])
    l.new(vo.outputs['Distance'],lt.inputs[0]); l.new(lt.outputs[0],mx.inputs[0]); l.new(mx.outputs[2],hs.inputs['Color'])
    if on:
        for i in range(15): paper(PA,(R.uniform(-2.1,2.1),R.uniform(-.7,.1) if i%3 else 1.1,R.uniform(.06,.2)),R.uniform(.5,.85),i,(R.uniform(-.9,.9),R.uniform(-.9,.9),R.uniform(0,6)))
        FR=mat('frame','#2E8C82',rough=.6,bump=.05,sheen=0,var=.03); TY=mat('tyre','#2A2624',rough=.9,bump=.2); ST=mat('steel','#D9DDE0',rough=.45,bump=0,sheen=0); ST.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.6; LE=mat('leather','#9A5B2E',rough=.75,bump=.2); L=[]
        rt=(math.pi/2,0,0)
        for x in(-1.25,1.25):
            L+=[torus((x,0,.72),.63,.075,TY,rt),torus((x,0,.72),.555,.022,WOOL,rt),cyl((x,0,.72),.07,.2,ST,rt)]
            for k in range(14): q=k*math.pi/7; L.append(put(rod((x,0,.72),(x+.55*math.cos(q),0,.72+.55*math.sin(q)),.007,.007),ST))
            L.append(tubec([(x+.76*math.cos(q),0,.72+.76*math.sin(q)) for q in [math.pi*(.12+.62*i/8) + (.1 if x<0 else .25) for i in range(9)]],.035,FR))
        for a_,b_,r_ in(((-1.25,0,.72),(-.72,0,1.62),.04),((-.62,0,1.55),(.78,0,1.66),.065),((-.78,0,1.82),(0,0,.72),.06),((0,0,.72),(.82,0,1.6),.065),((-1.25,0,.72),(0,0,.72),.04),((1.25,0,.72),(.76,0,1.86),.055)): L.append(put(smooth(rod(a_,b_,r_,r_)),FR))
        L+=[put(rod((-.78,0,1.8),(-.86,0,2.06),.035,.035),ST),put(rod((.76,0,1.84),(.68,0,2.2),.035,.035),ST),tubec([(.5,-.42,2.22),(.66,-.36,2.3),(.72,0,2.24),(.66,.36,2.3),(.5,.42,2.22)],.04,ST)]
        L+=[put(rod((.52,k*.41,2.23),(.32,k*.46,2.17),.06,.055),LE) for k in(-1,1)]
        sd=put(fuse([ball((-1.0,0,2.12),(.2,.2,.09)),ball((-.78,0,2.14),(.24,.1,.07)),ball((-1.1,0,2.14),(.13,.19,.09))],.02,4),LE); L.append(sd)
        L+=[cyl((0,-.09,.72),.17,.04,ST,rt),put(rod((0,-.14,.72),(.2,-.14,.42),.03,.03),ST),box((.2,-.2,.4),(.26,.16,.05),TY,.02),put(ball((.7,-.17,2.33),.075),GOLD)]
        BK=mat('basket','#C99A5B',rough=.9,bump=.6,scale_=30)
        for j in range(5): t=torus((1.12,0,1.72+j*.1),.27+.018*j,.035,BK); L.append(t)
        for k in range(16): q=k*math.pi/8; L.append(put(rod((1.12+.26*math.cos(q),.26*math.sin(q),1.68),(1.12+.35*math.cos(q),.35*math.sin(q),2.16),.022,.022),BK))
        L.append(bow((.05,-.12,1.62),.95,GOLD))
        grp(L,(0,.45,.1),(0,0,-.16),1.12)
        bow((-1.75,-.75,.42),1.1,GOLD,(-.5,.2,.3)); confetti(60)
    else:
        L=[]
        def tb(a,b,r=.13):
            o=rod(a,b,r,r*.95); return o
        def wheel(x):
            w=cyl((x,0,.72),.7,.24,PA,(math.pi/2,0,0),0,22); bpy.ops.object.select_all(action='DESELECT'); w.select_set(True); C.view_layer.objects.active=w; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); return w
        frame=[tb((-1.25,0,.72),(-.75,0,1.72)),tb((-.75,0,1.72),(.75,0,1.78)),tb((-.75,0,1.7),(0,0,.75)),tb((0,0,.75),(.75,0,1.75)),tb((-1.25,0,.72),(0,0,.75)),tb((1.25,0,.72),(.68,0,2.2)),tb((-.75,0,1.7),(-.86,0,2.1)),ball((-.92,0,2.14),(.42,.2,.13)),tb((.68,0,2.2),(.95,0,2.42),.12),tb((.95,-.42,2.42),(.95,.42,2.42),.11),ball((0,0,.75),(.26,.2,.26))]
        f=put(fuse(frame,.045,1),PA); L=[f,wheel(-1.25),wheel(1.25)]
        for o in L:
            t=bpy.data.textures.new('t','VORONOI'); t.noise_scale=.32; C.view_layer.objects.active=o
            if o is not f: m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=.05
            m=o.modifiers.new('d','DISPLACE'); m.texture=t; m.strength=.085; m.mid_level=.5
        TA=mat('tape','#EFE9D2',rough=.25,bump=0,sheen=0)
        for x,z,a in((-1.5,1.0,.6),(1.0,.55,-.4),(1.45,.95,.9),(-1.05,.45,.2)): L.append(box((x,-.165,z),(.34,.012,.13),TA,0,(0,a,0)))
        L.append(bow((.02,-.2,1.78),1.25,GOLD)); T=mat('tag','#EAD2A0',rough=.9); L.append(box((-.55,-.3,1.2),(.4,.02,.26),T,.01,(0,.3,0))); L.append(tubec([(-.42,-.3,1.27),(-.2,-.25,1.5),(0,-.2,1.75)],.01,WOOL))
        grp(L,(0,.35,.06),(0,0,-.16),1.12)
        gift((-2.15,1.7,.05),(.6,.5,.5),mat('g1','#2C7A50'),WOOL,.3); gift((2.25,1.5,.05),(.55,.5,.75),mat('g2','#EAD2A0'),RED,-.3)
def loaf(x,y,z,s=1,rot=0):
    CK=mat('loaf','#7A3D1E',bump=.7,scale_=16,var=.16); IC=mat('ic2','#FFFBF4',rough=.5,bump=.03,sheen=0,var=.01)
    b=put(fuse([box((0,0,.42),(1.5,.8,.7),CK,0),ball((0,0,.74),(.74,.4,.2))],.03,7),CK); L=[b]
    dr=[box((0,0,.86),(1.36,.68,.12),IC,0),ball((0,0,.9),(.7,.38,.12))]
    for k in range(7): X=-.6+k*.2; d=.16+.13*abs(math.sin(k*2.3)); dr+=[rod((X,-.36,.86),(X,-.405,.86-d),.085,.075),ball((X,-.405,.86-d),.08)]
    for k in range(4): Y=-.2+k*.17; dr+=[rod((.68,Y,.86),(.745,Y,.68-.08*(k%2)),.085,.07)]
    L.append(put(fuse(dr,.022,4),IC))
    cs=[mat('c%d'%i,c,rough=.35,bump=.05,sheen=0) for i,c in enumerate(('#C4141F','#2C7A50','#F2A51E'))]
    for i in range(16): L.append(box((R.uniform(-.68,.68),-.40,R.uniform(.12,.56)),(.09,.07,.09),cs[i%3],.02,(R.random()*3,R.random()*3,0)))
    for i,X in enumerate((-.45,-.15,.18,.47)): L.append(put(ball((X,-.05+.1*(-1)**i,1.04),.1),cs[0] if i%2==0 else cs[2])); L.append(put(ball((X+.14,-.1,1.0),(.12,.05,.03)),cs[1]))
    T=mat('tagm','#F0DDB2',rough=.9,bump=.1); L+=[box((.98,-.45,.42),(.42,.02,.28),T,.01,(0,.22,.1)),box((.98,-.465,.45),(.24,.01,.03),RED,0,(0,.22,.1)),box((.97,-.465,.38),(.17,.01,.03),DARK,0,(0,.22,.1)),tubec([(.8,-.44,.5),(.72,-.4,.7),(.6,-.3,.92)],.011,DARK)]
    return grp(L,(x,y,z),(0,0,rot),s)
def cake():
    pr=[]
    def trail(x0,y0,x1,y1,n):
        for i in range(n):
            t=i/(n-1); pr.append((x0+(x1-x0)*t+.17*math.sin(t*6)+(.11 if i%2 else -.11),y0+(y1-y0)*t))
    if on: trail(-1.95,-.25,-2.75,-1.25,9); trail(1.85,-.35,2.7,-1.25,9)
    else: trail(.75,-.75,2.6,-.95,13)
    h=snowfield(prints=pr,n=620); house(.55,3.6,1.25,'#3F7E86',h(.3,3.9)-.1); 
    for x,y,s in((-2.3,2.5,1.1),(2.45,2.6,1.15),(-1.55,4.2,1.1),(2.0,4.6,1.2),(-3.3,4.4,1.3)): tree(x,y,s,h(x,y))
    if on: loaf(-1.18,.0,h(-1.18,0)-.05,.98,.2); loaf(1.12,-.05,h(1.12,0)-.05,.98,-.18)
    else: loaf(-.35,.1,h(-.35,.1)-.05,1.4,.14)
    # the trash can that did not hold it
    CN=mat('can','#7E8C93',bump=.6,scale_=40); IN2=mat('inside','#3B4347',bump=.5)
    K=[cyl((0,0,.62),.46,1.24,CN,bev=.05),cyl((0,0,1.22),.41,.06,IN2,bev=0)]+[torus((0,0,z),.47,.035,CN) for z in(.12,.62,1.22)]
    cx,cy,sc=(1.85,.75,1.05) if not on else (.0,1.2,1.05)
    K+=[put(rod((.48*math.cos(q),.48*math.sin(q),.16),(.48*math.cos(q),.48*math.sin(q),1.18),.028,.028),CN) for q in [i*math.pi/9 for i in range(18)]]
    grp(K,(cx,cy,h(cx,cy)-.04),(.05,.07,0),sc)
    lx,ly=(1.75,-.3) if not on else (0,.1); grp([cyl((0,0,.04),.5,.08,CN,bev=.03),torus((0,0,.1),.12,.03,CN)],(lx,ly,h(lx,ly)+.03),(.12,.05,0),.8)
    flakes()
def oven():
    room('#DFA274'); hang('stars'); E=mat('enamel','#8CC3B4',rough=.45,bump=.02,sheen=0,var=.02); CH=mat('chrome','#D8DDE2',rough=.35,bump=0,sheen=0); CH.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.7
    ox=0 if not on else .1; oy=.9 if not on else 1.9
    box((ox,oy,1.02),(2.0,1.2,1.9),E,.12); box((ox,oy+.45,2.15),(2.0,.25,.5),E,.08); box((ox,oy,2.0),(1.9,1.1,.05),mat('hob','#3A3D44',rough=.5,bump=0),.02)
    for k in(-.45,.45): torus((ox+k,oy-.1,2.05),.25,.035,mat('ring','#22242A'))
    for k in range(4): cyl((ox-.66+k*.44,oy-.63,1.75),.1,.09,WHITEP,(math.pi/2,0,0)); box((ox-.66+k*.44,oy-.69,1.78),(.025,.02,.1),RED,0)
    box((ox,oy-.62,.92),(1.72,.07,1.2),E,.05); GI=emit('gi','#FF5A10',.7) if not on else mat('gi2','#3A2A26',rough=.3,bump=0)
    box((ox,oy-.655,.92),(1.24,.03,.72),GI,.03); tubec([(ox-.7,oy-.68,1.42),(ox-.66,oy-.8,1.44),(ox+.66,oy-.8,1.44),(ox+.7,oy-.68,1.42)],.04,CH)
    for q in(-.64,.64): box((ox+q,oy-.67,.92),(.06,.05,.8),CH,.015)
    for q in(-.38,.38): box((ox,oy-.67,.92+q),(1.34,.05,.06),CH,.015)
    SM=mat('smoke','#A7A6AC' if not on else '#D9D6D6',bump=.6,scale_=10,var=.12)
    def smoke(x,y,z,r,n,sp):
        o=put(fuse([ball((x+R.uniform(-sp,sp),y+R.uniform(-.2,.2),z+R.uniform(-sp*.45,sp*.45)),r*R.uniform(.55,1)) for _ in range(n)],.04,6),SM); fuzz(o,int(9000*r/.3),.07,.005)
    if not on:
        BK=mat('burnt','#17100E',bump=.9,scale_=14); put(fuse([ball((ox,oy-.70,.86),(.36,.07,.24)),rod((ox+.22,oy-.7,.8),(ox+.46,oy-.7,1.03),.09,.05),ball((ox+.48,oy-.7,1.06),.065),rod((ox-.22,oy-.7,.8),(ox-.46,oy-.7,1.03),.09,.05),ball((ox-.48,oy-.7,1.06),.065)],.02,3),BK); box((ox,oy-.7,.62),(1.05,.07,.05),CH,.01)
        point((ox,oy-1.1,.9),16,'#FF7A2A',.3); smoke(-.25,.7,2.55,.36,9,.55); smoke(.75,.9,2.85,.3,7,.4); smoke(-1.25,.8,2.35,.26,6,.3); smoke(1.25,.15,1.9,.17,5,.17); smoke(-1.2,.1,1.75,.15,4,.14)
        cyl((1.95,2.9,2.45),.3,.14,WHITEP,(math.pi/2,0,0),.04); put(ball((1.95,2.8,2.45),.07),emit('al','#FF1010',1.6)); point((1.95,2.55,2.45),3,'#FF2A2A',.05)
        for q in(.42,.54): torus((1.95,2.84,2.45),q,.013,RED,(math.pi/2,0,0))
    else:
        smoke(.4,1.8,2.6,.2,5,.25); CB=mat('card','#D8AE74',rough=.95,bump=.2); CB2=mat('card2','#E8C793',rough=.95,bump=.2)
        L=[box((0,0,.03),(2.5,2.3,.05),CB2,.01)]+[box((k*1.24,0,.14),(.03,2.3,.24),CB,.005) for k in(1,-1)]+[box((0,-1.14,.14),(2.5,.03,.24),CB,.005)]
        L.append(box((0,1.45,1.02),(2.5,.04,1.95),CB,.01,(-.28,0,0))); L.append(box((0,1.39,1.02),(2.3,.02,1.8),CB2,.01,(-.28,0,0)))
        cr=torus((0,0,.14),.95,.1,mat('crust','#C07F36',bump=.6,scale_=9,var=.2)); L.append(cr); L.append(cyl((0,0,.13),.95,.06,mat('sauce','#B3341C',bump=.4)))
        ch=put(ball((0,0,.155),(.88,.88,.045)),mat('cheese','#F3B63E',rough=.55,bump=.7,scale_=5,sheen=0,var=.12)); L.append(ch)
        PE=mat('pep','#B02A1C',rough=.5,bump=.3)
        for i in range(11): r=.28 if i<4 else .66; q=i*1.57+.4 if i<4 else i*.898; L.append(cyl((r*math.cos(q),r*math.sin(q),.205),.125,.025,PE,(R.uniform(-.1,.1),R.uniform(-.1,.1),0),.008))
        BA=mat('basil','#2F7A35',bump=.3)
        for i in range(8): q=i*2.4; r=.2+.08*i; L.append(put(ball((r*math.cos(q),r*math.sin(q),.215),(.1,.055,.018),(0,0,q)),BA))
        L+=[cyl((0,0,.42),.045,.42,mat('candle','#2C6FB5')),put(fuse([ball((0,0,.72),(.045,.045,.06)),rod((0,0,.73),(0,0,.85),.035,.004)],.012,2),emit('fl','#FFC04A',14))]
        g=grp(L,(-.05,.1,.36),(.42,0,.05),.98); point((-.05,-.15,1.25),16,'#FFB347',.05); box((-.05,.5,.12),(2.6,1.5,.24),mat('board','#7A4A25',bump=.5,scale_=9),.03); confetti(45)
{'dog':dog,'santa':santa,'cat':cat,'bulbs':bulbs,'snowman':snowman,'ginger':ginger,'bike':bike,'cake':cake,'oven':oven}[name]()
def feltall():
    skip=('bead','ey','wire','glow','in','w','gi','al','fl','sh','card','card2','mort','soot')
    C.view_layer.update(); groups={}
    for o in list(S.objects):
        if o.type not in('MESH','CURVE') or not o.data.materials or not o.data.materials[0]: continue
        if o.type=='MESH' and len(o.particle_systems): continue
        m=o.data.materials[0]; n=m.name.split('.')[0]
        if n in skip or (n.startswith('b') and n[1:].isdigit() and 'Emission Strength' in m.node_tree.nodes['Principled BSDF'].inputs and m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value>1): continue
        d=o.dimensions
        if max(d)<.075 or max(d)>11: continue
        fancy=any(q.type in('TEX_VORONOI','TEX_WAVE','SEPXYZ') for q in m.node_tree.nodes)
        groups.setdefault(m.name if not fancy else m.name+o.name,[]).append(o)
    for k,L in groups.items():
        bpy.ops.object.select_all(action='DESELECT')
        for o in L: o.select_set(True)
        C.view_layer.objects.active=L[0]; bpy.ops.object.convert(target='MESH')
        L=list(C.selected_objects); C.view_layer.objects.active=L[0]
        for o in L:
            if o.parent: mw=o.matrix_world.copy(); o.parent=None; o.matrix_world=mw
        if len(L)>1:
            for o in L:
                if o.data.users>1: o.data=o.data.copy()
            bpy.ops.object.join()
        o=C.view_layer.objects.active; bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
        A=sum(p.area for p in o.data.polygons); thin=A/max(1,len(L))<.12
        m=o.data.materials[0]; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=1; b.inputs['Metallic'].default_value=0; b.inputs['Sheen Weight'].default_value=.5
        for q in m.node_tree.nodes:
            if q.type=='BUMP': q.inputs['Strength'].default_value=max(.45,q.inputs['Strength'].default_value)
        nm=m.name.split('.')[0]; fine=nm in('chrome','tyre','steel','icing','ic2','cane','mug','cheese','pep','basil','crust','sauce','pr','cat','dark'); short=nm in('frame','can','brick','card','card2','whitep','leather','basket','plane','pb','enamel','hob','suit','boot','sole','gold','gold2','rib','hat','ear')
        if not thin and not fine and nm not in('can','inside','hatb') and A<30:
            q=o.modifiers.new('sub','SUBSURF'); q.subdivision_type='SIMPLE'; q.levels=q.render_levels=1 if len(L)>15 else 2
            t=bpy.data.textures.new('lump','CLOUDS'); t.noise_scale=.22; q=o.modifiers.new('lump','DISPLACE'); q.texture=t; q.strength=.03; q.mid_level=.5
        ln=.010 if fine else .014 if thin or short else .024
        fuzz(o,int(min(110000,max(600,A*(9500 if A<8 else 6000)))),ln,.0034,rnd=.6); o.particle_systems[-1].settings.factor_random=ln*.6
feltall()
tailsrc=src[src.index('# light'):]
tailsrc=tailsrc.replace('#FFC39A',sky[0]).replace('#5B9BD6',sky[1]).replace('exposure=.85','exposure=expo')
if indoor: tailsrc=tailsrc.replace("area((4.5,3.5,4),(0.6,0,1.2),1.5,420,'#FFC79A')","area((4.2,-1.5,4.4),(0.3,.5,1.0),2.2,260,'#FFD9B0')").replace('620','520').replace("120,'#CFE2FF'","170,'#FFF1E0'")
exec(tailsrc)
