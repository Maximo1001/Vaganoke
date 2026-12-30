
from pers_c import *
import openvdb
V=lambda *a:np.array(a,dtype=np.float32)
def el(p,c,r):
    c=V(*c);r=V(*r); q=(p-c)/r; k0=np.sqrt((q*q).sum(-1)); w=q/r; k1=np.sqrt((w*w).sum(-1))+1e-6; return k0*(k0-1)/k1
def rc(p,a,b,ra,rb):
    a=V(*a);b=V(*b); d=b-a; t=np.clip(((p-a)@d)/(d@d),0,1); q=p-a-t[...,None]*d; return np.sqrt((q*q).sum(-1))-(ra+(rb-ra)*t)
def sm(a,b,k): h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k*.25
def sub(a,b,k): return -sm(-a,b,k)
HC=np.array([0,-2.70,2.80]); HS=1.36; HA=math.radians(14)
def HF(p):
    p=np.asarray(p,dtype=float)-HC; y,z=p[...,1],p[...,2]; return np.stack([p[...,0],y*math.cos(HA)-z*math.sin(HA),y*math.sin(HA)+z*math.cos(HA)],-1)*HS+HC
def HI(p):
    p=(p-HC.astype(np.float32))/np.float32(HS); y,z=p[...,1],p[...,2]; c,s=np.float32(math.cos(HA)),np.float32(math.sin(HA)); return np.stack([p[...,0],y*c+z*s,-y*s+z*c],-1)+HC.astype(np.float32)
U_=lambda a,b,k:sm(a,b,k)
def sdf(P):
    p=np.array(P,dtype=np.float32); p[...,0]=np.abs(p[...,0]); x,y,z=p[...,0],p[...,1],p[...,2]
    d=el(p,(0,-.45,2.72),(1.02,1.55,1.12))
    U=lambda e,k:sm(d,e,k)
    d=U(el(p,(0,.75,2.55),(1.0,1.35,.98)),.35); d=U(el(p,(0,-1.0,3.50),(.60,1.05,.80)),.55); d=U(el(p,(0,1.75,2.88),(.80,.85,.78)),.45)
    d=U(el(p,(.70,-1.30,2.62),(.40,.62,1.0)),.28); d=U(el(p,(.60,1.72,2.55),(.46,.72,.90)),.30)
    d=U(rc(p,(0,-1.5,3.05),(0,-2.55,2.86),.84,.52),.45); d=U(el(p,(0,-2.0,2.12),(.17,.85,.62)),.40)
    d=U(el(p,(.42,-1.75,2.25),(.34,.42,.46)),.30)
    # patas
    d=U(rc(p,(.70,-1.32,2.2),(.72,-1.02,1.58),.46,.33),.30); d=U(rc(p,(.72,-1.02,1.58),(.70,-1.22,.94),.32,.21),.16); d=U(el(p,(.70,-1.25,.90),(.235,.25,.27)),.12); d=U(rc(p,(.70,-1.21,.86),(.70,-1.18,.40),.185,.165),.12); d=U(el(p,(.70,-1.21,.33),(.215,.23,.17)),.10)
    d=U(rc(p,(.64,1.70,2.4),(.72,1.35,1.60),.62,.38),.35); d=U(rc(p,(.72,1.35,1.60),(.70,2.02,1.06),.34,.19),.18); d=U(el(p,(.70,2.06,1.06),(.19,.23,.25)),.12); d=U(rc(p,(.70,2.03,1.0),(.70,1.93,.42),.175,.16),.12); d=U(el(p,(.70,1.89,.33),(.21,.225,.17)),.10)
    # tendones: surcos en las cañas
    d=sub(d,rc(p,(.90,-1.13,.80),(.88,-1.12,.45),.05,.04),.07); d=sub(d,rc(p,(.89,2.10,.92),(.87,2.0,.48),.05,.04),.07)
    # cabeza
    pw=p; p=HI(p); x,y,z=p[...,0],p[...,1],p[...,2]
    h=el(p,(0,-2.88,2.88),(.43,.46,.40)); H=lambda e,k:sm(h,e,k)
    h=H(rc(p,(0,-2.98,2.74),(0,-3.70,2.15),.38,.285),.22); h=H(rc(p,(0,-2.92,2.44),(0,-3.62,1.96),.27,.17),.16); h=H(el(p,(.24,-2.95,2.52),(.17,.30,.27)),.14)
    h=H(el(p,(0,-3.84,2.08),(.295,.18,.23)),.12); h=H(el(p,(.155,-3.90,2.07),(.12,.13,.13)),.08); h=H(el(p,(0,-3.72,1.87),(.19,.17,.11)),.09)
    h=H(rc(p,(.12,-3.31,2.87),(.36,-3.10,3.00),.095,.10),.09); h=H(el(p,(.19,-2.86,3.17),(.17,.18,.15)),.16); h=H(rc(p,(.30,-3.20,2.66),(.20,-3.60,2.34),.06,.04),.09)
    h=sub(h,el(p,(.40,-3.20,2.80),(.10,.12,.085)),.09); h=sub(h,el(p,(.170,-4.00,2.10),(.066,.095,.055)),.05); h=sub(h,rc(p,(.21,-4.03,2.10),(.27,-3.93,2.16),.024,.012),.03)
    mouth=np.maximum(np.abs(z-(1.925+.23*(-3.80-y)*-1.0*.0+ .30*np.clip(y+3.86,0,.5)))-.014,np.maximum(-.02-(x),np.maximum(y+3.40,-4.1-y))); h=sub(h,mouth,.045)
    for q in range(6): h=sub(h,rc(p,(0,-3.62+q*.066,2.545+q*.058),(.23,-3.55+q*.066,2.42+q*.055),.020,.008),.040)
    h=U_(h,rc(p,(.16,-3.86,2.27),(.27,-3.62,2.33),.045,.03),.07); h=sub(h,rc(p,(.29,-3.60,2.22),(.24,-3.40,2.05),.03,.012),.06)
    d=sm(d,h*np.float32(HS),.30)
    return d
def nrm(P,e=.012):
    P=np.asarray(P,dtype=np.float32); g=np.stack([sdf(P+V(*(e*(i==k) for k in range(3))))-sdf(P-V(*(e*(i==k) for k in range(3)))) for i in range(3)],-1); return g/(np.linalg.norm(g,axis=-1,keepdims=True)+1e-9)
VX=.02
def cuerpo():
    lo=V(-1.4,-4.3,.1); n=(141,350,218); X=np.arange(71)*VX; Y=lo[1]+np.arange(n[1])*VX; Z=lo[2]+np.arange(n[2])*VX; D=np.empty((71,n[1],n[2]),dtype=np.float32)
    for i,x in enumerate(X):
        yy,zz=np.meshgrid(Y,Z,indexing="ij"); D[i]=sdf(np.stack([np.full_like(yy,x),yy,zz],-1))
    F=np.concatenate([D[:0:-1],D],0); g=openvdb.FloatGrid(1.0); g.copyFromArray(F.astype(np.float32)); pts,q=g.convertToQuads(isovalue=0.0); pts=pts*VX+V(-70*VX,lo[1],lo[2])
    vk.kill("BUEY"); me=bpy.data.meshes.new("BUEY"); me.from_pydata(pts.tolist(),[],[tuple(int(v) for v in f[::-1]) for f in q]); me.update(); o=bpy.data.objects.new("BUEY",me); vk.put(o,"Cuerpo"); a=cos(me); a=smooth(a,edges(me),3,None,.4); setcos(me,a); shade(o)
    ce=np.empty(len(me.polygons)*3); me.polygons.foreach_get("center",ce); no=np.empty(len(me.polygons)*3); me.polygons.foreach_get("normal",no); ce=ce.reshape(-1,3)[::97]; no=no.reshape(-1,3)[::97]
    if (nrm(ce)*no).sum(-1).mean()<0: me.flip_normals()
    mat(o,"barro",(.55,.50,.46)); return len(me.vertices),len(me.polygons)
def estudio():
    sc=bpy.context.scene; w=sc.world or bpy.data.worlds.new("W"); sc.world=w; w.use_nodes=True; b=w.node_tree.nodes.get("Background"); b.inputs[0].default_value=(.40,.50,.44,1); b.inputs[1].default_value=.75
    for n,e,rot,sh in(("SOL",2.6,(.80,.10,-.62),True),("RELLENO",.25,(-1.0,.2,.5),False)):
        if not bpy.data.objects.get(n): l=bpy.data.objects.new(n,bpy.data.lights.new(n,"SUN")); vk.put(l,"Estudio"); l.data.angle=.02
        l=bpy.data.objects[n]; l.data.energy=e; l.rotation_euler=rot; l.data.use_shadow=sh
    sc.view_settings.view_transform="Standard"; sc.render.engine="BLENDER_EEVEE"
def vista(dist=13,az=48,z=2.3):
    for w in bpy.context.window_manager.windows:
        for ar in w.screen.areas:
            if ar.type=="VIEW_3D":
                sp=ar.spaces.active; sp.shading.type="RENDERED"; sp.overlay.show_overlays=False; from mathutils import Euler; r=sp.region_3d; r.view_location=(0,-.6,z); r.view_distance=dist; r.view_rotation=Euler((R(84),0,R(az))).to_quaternion(); r.view_perspective="PERSP"
def foto(n,det=True,s=24):
    vk.sheet(n,[dict(az=0),dict(az=48),dict(az=90)],dist=25,target=(0,-.7,3.05),lens=70,w=900,h=860,samples=s)
    if det: vk.sheet(n+"_cara",[dict(az=8,target=(0,-3.2,2.55),dist=6.5,el=3),dict(az=58,target=(0,-3.0,2.55),dist=6.5,el=4)],lens=70,w=1000,h=800,samples=s)
