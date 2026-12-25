# Grandma and the reindeer, plus the shared materials and helpers. Christmas Chaos, by Janelle (@janelle, github.com/ghanemja), janelle.builds
# usage: grandma.py <out.png> <scale> <samples> [pop]
import bpy, math, random, sys
from mathutils import Vector, Euler
out,scale,samples=sys.argv[1],float(sys.argv[2]),int(sys.argv[3])
random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; C=bpy.context
def lin(h): 
    h=h.lstrip('#'); return tuple(((int(h[i:i+2],16)/255)**2.2) for i in (0,2,4))+(1,)
def mat(name,col,rough=1,bump=.25,scale_=60,sheen=.5,sss=0,var=.12):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']
    b.inputs['Roughness'].default_value=rough; b.inputs['Sheen Weight'].default_value=sheen; b.inputs['Specular IOR Level'].default_value=.15
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.12,.16,.22)
    t=n.new('ShaderNodeTexCoord'); no=n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=scale_; no.inputs['Detail'].default_value=6
    l.new(t.outputs['Object'],no.inputs['Vector'])
    bu=n.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=bump; bu.inputs['Distance'].default_value=.03; l.new(no.outputs['Fac'],bu.inputs['Height']); l.new(bu.outputs['Normal'],b.inputs['Normal'])
    mx=n.new('ShaderNodeMapRange'); mx.inputs['To Min'].default_value=1-var; mx.inputs['To Max'].default_value=1+var; l.new(no.outputs['Fac'],mx.inputs['Value'])
    hs=n.new('ShaderNodeHueSaturation'); hs.inputs['Color'].default_value=lin(col); l.new(mx.outputs['Result'],hs.inputs['Value']); l.new(hs.outputs['Color'],b.inputs['Base Color'])
    m['hs']=1; return m
def emit(name,col,k):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=lin(col); b.inputs['Emission Strength'].default_value=k; b.inputs['Base Color'].default_value=lin(col); return m
def stripes(m,c2,freq):
    n=m.node_tree.nodes; l=m.node_tree.links; hs=[x for x in n if x.type=='HUE_SAT'][0]; t=n.new('ShaderNodeTexCoord'); sx=n.new('ShaderNodeSeparateXYZ'); l.new(t.outputs['Object'],sx.inputs[0])
    ma=n.new('ShaderNodeMath'); ma.operation='MULTIPLY'; ma.inputs[1].default_value=freq; l.new(sx.outputs['Z'],ma.inputs[0]); fr=n.new('ShaderNodeMath'); fr.operation='FRACT'; l.new(ma.outputs[0],fr.inputs[0]); gt=n.new('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=.5; l.new(fr.outputs[0],gt.inputs[0])
    mix=n.new('ShaderNodeMix'); mix.data_type='RGBA'; mix.inputs[6].default_value=hs.inputs['Color'].default_value; mix.inputs[7].default_value=lin(c2); l.new(gt.outputs[0],mix.inputs[0]); l.new(mix.outputs[2],hs.inputs['Color'])
def put(o,m): o.data.materials.clear(); o.data.materials.append(m); return o
def ball(p,r,rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=p,rotation=rot); o=C.object; o.scale=r if hasattr(r,'__len__') else (r,)*3; return o
def rod(a,b,r1,r2):
    a,b=Vector(a),Vector(b); d=b-a; bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=r1,radius2=r2,depth=d.length,location=(a+b)/2,rotation=d.to_track_quat('Z','Y').to_euler()); return C.object
def fuse(objs,vox=.03,it=8):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    C.view_layer.objects.active=objs[0]; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); bpy.ops.object.join(); o=C.object
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=vox; m.use_smooth_shade=True; bpy.ops.object.modifier_apply(modifier='r')
    m=o.modifiers.new('s','SMOOTH'); m.iterations=it; m.factor=.5; bpy.ops.object.modifier_apply(modifier='s'); return o
def fuzz(o,n,length,rad=.004,rough=.02,child=0,slot=1,rnd=.5):
    C.view_layer.objects.active=o; o.modifiers.new('h','PARTICLE_SYSTEM'); ps=o.particle_systems[-1].settings; ps.type='HAIR'; ps.count=n; ps.hair_length=length; ps.hair_step=3; ps.render_step=3; ps.root_radius=rad/.01*1.0; ps.tip_radius=rad/.01*.25; ps.radius_scale=.01; ps.material=slot; ps.length_random=rnd
    ps.use_advanced_hair=True; ps.factor_random=length*.35; ps.brownian_factor=.0; ps.emit_from='FACE'; ps.use_modifier_stack=True
    if child: ps.child_type='SIMPLE'; ps.rendered_child_count=child; ps.child_radius=.05; ps.roughness_2=rough
def tubec(pts,r,m,taper=None):
    cu=bpy.data.curves.new('c','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=4; cu.use_fill_caps=True; sp=cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1)
    for i,(bp,p) in enumerate(zip(sp.bezier_points,pts)): bp.co=p; bp.handle_left_type=bp.handle_right_type='AUTO'; bp.radius=1-(taper or 0)*i/(len(pts)-1)
    o=bpy.data.objects.new('c',cu); S.collection.objects.link(o); cu.materials.append(m); return o
FUR=mat('fur','#A9673A'); CREAM=mat('cream','#EFDDBF'); RED=mat('red','#C4141F'); WOOL=mat('wool','#FBF5EA'); DARK=mat('dark','#4A2A1A',bump=.5,scale_=25); BEAD=mat('bead','#0A0808',rough=.25,bump=0,sheen=0); GREEN=mat('green','#2C7A50'); 
SNOW=mat('snow','#F7FAFF',rough=.9,bump=.5,scale_=22,sheen=0,sss=.35,var=.01); SOCK=mat('sock','#F4E9D8',bump=.6,scale_=40); stripes(SOCK,'#1F6B4C',5.2)
# ground
bpy.ops.mesh.primitive_grid_add(x_subdivisions=560,y_subdivisions=560,size=24,location=(0,5,0)); g=put(C.object,SNOW)
def hill(x,y):
    z=.10*math.sin(x*.8+1)*math.cos(y*.7)+.05*math.sin(x*2.1+y)
    d=((x+1.15)/1.05)**2+((y-.1)/.8)**2; z+=.66*math.exp(-(d*1.15)**1.5)
    if y>3: z+=.35*(y-3)*.35+.3*math.sin(x*.5)*min(1,(y-3)/3)
    return z
for v in g.data.vertices: w=g.matrix_world@v.co; v.co.z=hill(w.x,w.y)
# hoofprints: pressed dents, from the drift to the reindeer
prints=[(-.55,-.75),(-.38,-.66),(-.1,-.86),(.08,-.77),(.38,-.8),(.56,-.7)]
for v in g.data.vertices:
    w=g.matrix_world@v.co
    for a,b in prints:
        d=((w.x-a)/.06)**2+((w.y-b)/.09)**2
        if d<4: v.co.z-=.17*math.exp(-d)
for p in g.data.polygons: p.use_smooth=True
m=g.modifiers.new('sub','SUBSURF'); m.levels=0; m.render_levels=0
# reindeer: faces +x, then turns to the camera
D=[]
b=fuse([ball((-.05,0,1.0),(.52,.33,.34)),ball((-.38,0,1.02),(.27,.31,.32)),ball((.3,0,1.04),(.28,.29,.33)),rod((.32,0,1.1),(.52,0,1.75),.24,.16),
  rod((.32,.15,.95),(.34,.17,.02),.12,.075),rod((.36,-.15,.95),(.40,-.17,.02),.12,.075),rod((-.42,.16,.95),(-.44,.18,.02),.13,.075),rod((-.40,-.16,.95),(-.36,-.18,.02),.13,.075)],.03,10); put(b,FUR); fuzz(b,26000,.055); D.append(b)
h=fuse([ball((.58,0,1.9),(.29,.27,.27)),ball((.8,0,1.83),(.24,.19,.17))],.025,8); put(h,FUR); fuzz(h,13000,.045); D.append(h)
mz=put(ball((.9,0,1.81),(.17,.175,.145)),CREAM); fuzz(mz,5000,.035); D.append(mz)
D.append(put(ball((1.07,0,1.88),.088),RED)); fuzz(D[-1],2500,.02)
tl=put(ball((-.68,0,1.16),(.13,.08,.16),(0,-.6,0)),CREAM); fuzz(tl,3000,.06); D.append(tl)
for s in (1,-1):
    e=put(ball((.45,s*.36,2.0),(.07,.2,.1),(s*.35,0,s*.2)),FUR); fuzz(e,3000,.04); D.append(e)
    D.append(put(ball((.785,s*.165,1.985),.05),BEAD)); w=put(ball((.822,s*.178,2.012),.012),emit('w','#ffffff',1)); D.append(w)
    for q in ((.33,-.16) ,): pass
    A=(.5,s*.1,2.12); D+= [tubec([A,(.44,s*.26,2.38),(.42,s*.44,2.56),(.46,s*.46,2.86)],.038,DARK,.55), tubec([(.43,s*.33,2.46),(.56,s*.32,2.62),(.6,s*.27,2.74)],.028,DARK,.5), tubec([(.42,s*.44,2.58),(.42,s*.6,2.68),(.44,s*.68,2.8)],.026,DARK,.5)]
    D.append(tubec([(.76,s*.12,2.075),(.8,s*.17,2.1),(.775,s*.225,2.07)],.012,DARK))
for x,y in ((.34,.17),(.40,-.17),(-.44,.18),(-.36,-.18)): D.append(put(rod((x,y,-.02),(x,y,.17),.092,.085),DARK))
# scarf: ribbed wool ring and two tails
for k in range(3):
    bpy.ops.mesh.primitive_torus_add(major_radius=.225-.012*k,minor_radius=.062,major_segments=60,location=(.43+.025*k,0,1.40+.085*k),rotation=(0,.36,0)); t=put(C.object,RED); 
    for p in t.data.polygons:p.use_smooth=True
    fuzz(t,3500,.03); D.append(t)
tail=tubec([(.62,-.12,1.42),(.72,-.17,1.2),(.72,-.2,.95)],.075,RED); D.append(tail)
root=bpy.data.objects.new('deer',None); S.collection.objects.link(root)
for o in D: o.parent=root
root.location=(1.12,.25,hill(1.12,.25)-.05); root.rotation_euler=(0,0,math.radians(-60)); root.scale=(1.06,)*3
# Grandma: stockings and slippers
def grandma(base,lean,turn,toe):
    L=[]; r=bpy.data.objects.new('leg',None); S.collection.objects.link(r)
    c=fuse([rod((0,0,-.4),(0,0,.86),.17,.125),ball((0,0,.86),.13)],.025,4); put(c,SOCK); fuzz(c,6000,.02,.003); L.append(c)
    s=fuse([ball((0,0,1.0),(.2,.18,.2)),ball((.2,0,1.05),(.26,.17,.15)),ball((.44,0,1.0),(.2,.19,.18))],.025,8); put(s,RED); fuzz(s,12000,.04); L.append(s)
    bpy.ops.mesh.primitive_torus_add(major_radius=.155,minor_radius=.05,location=(0,0,.84)); q=put(C.object,WOOL); fuzz(q,7000,.05); L.append(q)
    q=put(ball((.66,0,.98),.1),WOOL); fuzz(q,6000,.06); L.append(q)
    sole=put(ball((.16,0,1.19),(.30,.12,.03)),CREAM); L.append(sole)
    for o in L:o.parent=r
    r.location=base; r.rotation_euler=(lean[0],lean[1],0); r.rotation_euler=(Euler((lean[0],lean[1],0)).to_matrix()@Euler((0,0,turn)).to_matrix()).to_euler()
grandma((-1.42,.05,.52),(.05,-.16),math.radians(200),0)
grandma((-.93,.05,.55),(.0,.22),math.radians(-28),0)
# her glasses
WIRE=mat('wire','#B98A2E',rough=.35,bump=0,sheen=0); WIRE.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=1
gl=bpy.data.objects.new('gl',None); S.collection.objects.link(gl)
for x in (-.13,.13):
    bpy.ops.mesh.primitive_torus_add(major_radius=.105,minor_radius=.011,major_segments=48,location=(x,0,0),rotation=(math.pi/2,0,0)); C.object.parent=gl; put(C.object,WIRE)
for pts in ([(-.03,0,.03),(0,0,.05),(.03,0,.03)],[(-.235,0,.02),(-.25,.2,.03),(-.24,.38,-.03)],[(.235,0,.02),(.25,.2,.03),(.24,.38,-.03)]): tubec(pts,.011,WIRE).parent=gl
gl.location=(-.2,-.72,hill(-.2,-.72)+.09); gl.rotation_euler=(-.55,.12,.3)
if len(sys.argv)>4:
    gl.parent=root; gl.location=(.905,0,1.985); gl.rotation_euler=(0,0,math.pi/2); gl.scale=(1.3,1.0,1.3)
    LE=mat('bag','#5A2A6B',rough=.55,bump=.12,scale_=90,sheen=0); bx,by,bz=.43,-.62,2.14; B=[]
    bpy.ops.mesh.primitive_cube_add(size=1,location=(bx,by,bz)); o=C.object; o.scale=(.17,.50,.34); mo=o.modifiers.new('b','BEVEL'); mo.width=.06; mo.segments=5; bpy.ops.object.shade_smooth(); fuzz(put(o,LE),5000,.014,.003); B.append(o)
    bpy.ops.mesh.primitive_cube_add(size=1,location=(bx+.02,by,bz+.09)); o=C.object; o.scale=(.18,.52,.17); mo=o.modifiers.new('b','BEVEL'); mo.width=.05; mo.segments=5; bpy.ops.object.shade_smooth(); fuzz(put(o,LE),5000,.014,.003); B.append(o)
    B.append(put(ball((bx+.115,by,bz+.02),.035),WIRE)); B.append(tubec([(bx,by-.17,bz+.16),(bx,by-.11,bz+.42),(bx,by,bz+.53),(bx,by+.11,bz+.42),(bx,by+.17,bz+.16)],.016,LE))
    for o in B: o.parent=root
# bottle-brush trees
def tree(x,y,s):
    z=hill(x,y)
    put(rod((x,y,z-.1),(x,y,z+.3*s),.07*s,.06*s),DARK)
    bpy.ops.mesh.primitive_cone_add(vertices=40,radius1=.34*s,radius2=.02,depth=2.0*s,location=(x,y,z+1.25*s)); o=C.object
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=5); bpy.ops.object.mode_set(mode='OBJECT')
    put(o,GREEN); o.data.materials.append(WOOL); fuzz(o,9000,.26*s,.006,rnd=.35); fuzz(o,900,.275*s,.007,slot=2,rnd=.2)
tree(-2.35,2.4,1.15); tree(-1.45,3.6,1.0); tree(2.5,2.3,1.25); tree(1.35,4.6,1.0); tree(3.4,4.0,1.2); tree(-3.5,4.4,1.3)
# a little house with its lights on
hx,hy=.12,5.0; hz=hill(hx,hy)
bpy.ops.mesh.primitive_cube_add(size=1,location=(hx,hy,hz+.6)); o=put(C.object,mat('wall','#B5462F',scale_=8)); o.scale=(1.7,1.2,1.5); fuzz(o,16000,.03)
for s in(1,-1):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(hx+s*.5,hy,hz+1.80),rotation=(0,s*.74,0)); o=put(C.object,SNOW); o.scale=(1.55,1.6,.17); dv=o.modifiers.new('b','BEVEL'); dv.width=.05; dv.segments=4; fuzz(o,9000,.035)
me=bpy.data.meshes.new('g'); a=.85; me.from_pydata([(-a,-.6,0),(a,-.6,0),(0,-.6,.78),(-a,.6,0),(a,.6,0),(0,.6,.78)],[],[(0,1,2),(3,5,4),(0,3,4,1),(1,4,5,2),(0,2,5,3)]); o=bpy.data.objects.new('g',me); S.collection.objects.link(o); o.location=(hx,hy,hz+1.34); me.materials.append(bpy.data.materials['wall'])
bpy.ops.mesh.primitive_cylinder_add(radius=.16,depth=.05,location=(hx,hy-.61,hz+1.62),rotation=(math.pi/2,0,0)); put(C.object,emit('w2','#FFB347',5))
for x in(-.42,.42):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(hx+x,hy-.61,hz+.75)); o=put(C.object,emit('win','#FFB347',4)); o.scale=(.34,.04,.42)
# falling snow
for _ in range(70): put(ball((random.uniform(-3.4,3.4),random.uniform(-2,4),random.uniform(1.2,5)),random.uniform(.014,.03)),WOOL)
# light
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; n=w.node_tree.nodes; l=w.node_tree.links; bg=n['Background']
tc=n.new('ShaderNodeTexCoord'); sx=n.new('ShaderNodeSeparateXYZ'); cr=n.new('ShaderNodeValToRGB'); l.new(tc.outputs['Generated'],sx.inputs[0]); l.new(sx.outputs['Z'],cr.inputs[0]); l.new(cr.outputs[0],bg.inputs[0])
cr.color_ramp.elements[0].position=.02; cr.color_ramp.elements[0].color=lin('#FFC39A'); cr.color_ramp.elements[1].position=.24; cr.color_ramp.elements[1].color=lin('#5B9BD6'); bg.inputs[1].default_value=.85
def area(p,t,size,e,c):
    d=bpy.data.lights.new('a','AREA'); d.size=size; d.energy=e; d.color=lin(c)[:3]; o=bpy.data.objects.new('a',d); S.collection.objects.link(o); o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
area((-4.5,-4,5.2),(0,0,.8),1.8,620,'#FFE2BC'); area((4.5,3.5,4),(0.6,0,1.2),1.5,420,'#FFC79A'); area((3,-6,3),(0,0,1),5,120,'#CFE2FF')
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co; co.location=(.05,-9.2,2.15); co.rotation_euler=(Vector((.05,0,1.12))-co.location).to_track_quat('-Z','Y').to_euler(); cam.lens=59; cam.shift_y=-.105
cam.dof.use_dof=True; cam.dof.focus_distance=9.1; cam.dof.aperture_fstop=.75
S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=samples; S.cycles.use_denoising=True; S.cycles.max_bounces=5; S.cycles_curves.shape='RIBBONS'
S.render.resolution_x=int(684*scale); S.render.resolution_y=int(716*scale); S.render.threads_mode='AUTO'
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Punchy'; S.view_settings.exposure=.85
S.render.image_settings.file_format='PNG'; S.render.filepath=out; bpy.ops.render.render(write_still=True)
