
from boss_d import *
from mathutils import Quaternion
PATAS={"dL":(.70,1),"dR":(.70,-1),"tL":(.70,1),"tR":(.70,-1)}
def huesos():
    vk.kill("BUEY_RIG"); ar=bpy.data.armatures.new("BUEY_RIG"); o=bpy.data.objects.new("BUEY_RIG",ar); vk.put(o,"Esqueleto"); solo(o); H=lambda q:tuple(HF(q))
    with bpy.context.temp_override(**ctx()):
        bpy.ops.object.mode_set(mode="EDIT"); E=ar.edit_bones
        def b(n,h,t,p=None,df=True):
            x=E.new(n); x.head=h; x.tail=t; x.use_deform=df
            if p: x.parent=E[p]
        b("raiz",(0,0,0),(0,-.6,0)); b("cuerpo",(0,.3,2.8),(0,-.3,2.8),"raiz"); b("pelvis",(0,1.0,2.95),(0,2.2,2.95),"cuerpo"); b("lomo",(0,1.0,3.0),(0,0,3.05),"cuerpo"); b("pecho",(0,0,3.05),(0,-1.35,3.15),"lomo"); b("cuello",(0,-1.45,3.10),(0,-2.35,2.95),"pecho"); b("cabeza",tuple(HC),H((0,-3.9,2.1)),"cuello"); b("mandibula",H((0,-2.95,2.45)),H((0,-3.75,1.85)),"cabeza")
        for s,S in((1,"L"),(-1,"R")):
            m=lambda q:(q[0]*s,q[1],q[2])
            b("oreja"+S,m(H((.36,-2.74,2.93))),m(H((1.0,-2.70,2.75))),"cabeza")
            for k,ps,pa in(("d",[(.70,-1.38,2.35),(.72,-1.00,1.58),(.70,-1.26,.92),(.70,-1.21,.33)],"pecho"),("t",[(.64,1.70,2.55),(.72,1.34,1.60),(.70,2.07,1.06),(.70,1.90,.33)],"pelvis")):
                q=ps[3]; b(k+"1"+S,m(ps[0]),m(ps[1]),pa); b(k+"2"+S,m(ps[1]),m(ps[2]),k+"1"+S); b(k+"3"+S,m(ps[2]),m(ps[3]),k+"2"+S); b(k+"4"+S,m(q),m((q[0],q[1]-.26,.05)),k+"3"+S); b("ik_"+k+S,m(q),m((q[0],q[1]-.26,.05)),"raiz",False)
        T=[(0,2.45,3.32),(0,2.80,3.08),(.05,2.93,2.62),(.12,2.97,2.10),(.16,2.98,1.10)]
        for i in range(4): b("cola%d"%(i+1),T[i],T[i+1],"cola%d"%i if i else "pelvis")
        B=TS@Vector((0,0,.1)); b("santuario",tuple(B),tuple(TS@Vector((0,0,1.4))),"lomo")
        for q,(x,y,h_) in enumerate(((.74,-.72,1.25),(-.76,.74,1.55),(-.72,-.76,.95))): c=TS@Vector((x+.05*math.copysign(1,x),y-.07,.34+h_-.04)); ax=(TS.to_3x3()@Vector((0,-1,.12))).normalized(); b("molino%d"%q,tuple(c),tuple(c+ax*.3),"santuario")
        b("cuelgaL",tuple(CU_L[42]),tuple(CU_L[42]+Vector((0,0,-.8))),"cabeza"); b("cuelgaP",tuple(CU_L[92]),tuple(CU_L[92]+Vector((0,0,-.7))),"cabeza"); b("cuelgaR",tuple(CU_R[47]),tuple(CU_R[47]+Vector((0,0,-.8))),"cabeza"); b("cuelgaQ",tuple(CU_R[85]),tuple(CU_R[85]+Vector((0,0,-.6))),"cabeza")
        c=Vector(HF((0,-4.02,1.985))); b("argolla",tuple(c),tuple(c+Vector((0,0,-.3))),"cabeza"); b("soga",tuple(c+Vector((0,0,-.3))),tuple(c+Vector((0,0,-.95))),"argolla")
        for s,S in((1,"L"),(-1,"R")): b("flanco"+S,(1.12*s,.4,2.75),(1.18*s,.4,1.7),"lomo")
        for i,(c,d_,nm) in enumerate(EST): q=sup(c,d_); b("estaca%d"%i,tuple(q),tuple(q+nv(q)*.9),("pecho","pelvis","cuello")[i])
        bpy.ops.object.mode_set(mode="OBJECT")
    for S in "LR":
        for k in "dt":
            pb=o.pose.bones[k+"3"+S]; c=pb.constraints.new("IK"); c.target=o; c.subtarget="ik_"+k+S; c.chain_count=3; c.iterations=60; pb=o.pose.bones[k+"4"+S]; c=pb.constraints.new("COPY_ROTATION"); c.target=o; c.subtarget="ik_"+k+S
    o.show_in_front=True; ar.display_type="STICK"; return len(ar.bones)
def pesos():
    sk=bpy.data.objects["BUEY_RIG"]; NB=[b.name for b in sk.data.bones if b.use_deform]; ix={n:i for i,n in enumerate(NB)}; CB=["pelvis","lomo","pecho","cuello","cabeza"]+[k+str(i)+S for k in "dt" for i in(1,2,3,4) for S in "LR"]
    b=bpy.data.objects["BUEY"]; t=bpy.data.objects.new("_p",b.data.copy()); vk.put(t,"Esqueleto"); t.modifiers.clear() if t.modifiers else None; t.vertex_groups.clear()
    for n in NB: sk.data.bones[n].use_deform=n in CB
    solo(t,sk); bpy.context.view_layer.objects.active=sk
    with bpy.context.temp_override(**ctx()): bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    for n in NB: sk.data.bones[n].use_deform=True
    B=cos(t.data); W=np.zeros((len(B),len(NB))); g={x.index:x.name for x in t.vertex_groups}
    for v in t.data.vertices:
        for q in v.groups:
            if g[q.group] in ix: W[v.index,ix[g[q.group]]]=q.weight
    bad=W.sum(1)<.02; bpy.data.objects.remove(t)
    # la cabeza va rígida; la mandíbula se reparte por posición
    h=HI(np.c_[np.abs(B[:,0]),B[:,1:]].astype(np.float32)); hd=ss(-2.72,-3.0,h[:,1])*(B[:,2]>1.1)*(B[:,1]<-2.4); R1=np.zeros_like(W); R1[:,ix["cabeza"]]=1; W=W*(1-hd)[:,None]+R1*hd[:,None]; jw=ss(.02,-.05,h[:,2]-(1.965+.30*np.clip(h[:,1]+3.86,0,.9)))*ss(-2.95,-3.25,h[:,1])*(h[:,1]<-2.9); R1=np.zeros_like(W); R1[:,ix["mandibula"]]=1; W=W*(1-jw)[:,None]+R1*jw[:,None]
    ok=W.sum(1)>.02; kd=KDTree(int(ok.sum())); ids=np.nonzero(ok)[0]; [kd.insert(B[i],k) for k,i in enumerate(ids)]; kd.balance(); W=W/np.maximum(W.sum(1,keepdims=True),1e-6)
    def cp(P,n=5,only=None):
        O=np.zeros((len(P),len(NB)))
        for i,p in enumerate(P): q=kd.find_n(Vector(p),n); w=np.array([1/(d+.01)**2 for _,_,d in q]); O[i]=(W[[ids[k] for _,k,_ in q]]*w[:,None]).sum(0)/w.sum()
        if only: m=np.array([n in only for n in NB]); O=O*m; z=O.sum(1)<1e-4; O[z,ix[only[0]]]=1
        return O/np.maximum(O.sum(1,keepdims=True),1e-6)
    one=lambda n,k:np.eye(len(NB))[[ix[k]]*n]; TR=["lomo","pecho","pelvis"]
    def comp(me): # islas de malla
        n=len(me.vertices); lab=np.arange(n); e=edges(me)
        for _ in range(400):
            m=np.minimum(lab[e[:,0]],lab[e[:,1]]); l2=lab.copy(); np.minimum.at(l2,e[:,0],m); np.minimum.at(l2,e[:,1],m); l2=l2[l2]
            if (l2==lab).all(): break
            lab=l2
        return lab
    EP=[np.array(sup(c,d_)) for c,d_,_ in EST]
    for o in todos():
        a=cos(o.data); n=len(a); nm=o.name; x,y,z=a.T
        if o.get("n") and nm not in("PELO_COLA","PELO_OREJAS"): # cada mechón se mueve con su raíz
            q=o["n"]*o["S"]; r=a.reshape(-1,q,3)[:,:o["S"]].mean(1); O=np.repeat(cp(r),q,0)
        elif nm in("PELO_COLA","COLA"): v=np.clip((3.32-z)/2.2*4,.5,3.5); O=np.zeros((n,len(NB))); [O.__setitem__((slice(None),ix["cola%d"%(i+1)]),np.clip(1-np.abs(v-(i+.5)),0,1)) for i in range(4)]
        elif nm in("OREJAS","PELO_OREJAS"): O=np.where((x>0)[:,None],one(n,"orejaL"),one(n,"orejaR"))
        elif nm in("CUERNOS","OJOS","PARPADOS","CUERDAS_CUERNO"): O=one(n,"cabeza")
        elif nm in("TIRAS_CUERNO","CAMPANAS_CUERNO"):
            P=[np.array(sk.data.bones[k].head_local) for k in("cuelgaL","cuelgaP","cuelgaR","cuelgaQ")]; dd=np.stack([np.hypot(x-p[0],y-p[1]) for p in P]).argmin(0); O=np.eye(len(NB))[[ix[("cuelgaL","cuelgaP","cuelgaR","cuelgaQ")[k]] for k in dd]]
        elif nm=="ARGOLLA": O=one(n,"argolla")
        elif nm=="SOGA_NARIZ": k=ss(.0,.25,(sk.data.bones["soga"].head_local.z+.05)-z)[:,None]; O=one(n,"argolla")*(1-k)+one(n,"soga")*k
        elif nm=="PEZUNAS": O=np.zeros((n,len(NB))); O[np.arange(n),[ix[("d" if yy<0 else "t")+"4"+("L" if xx>0 else "R")] for xx,yy in zip(x,y)]]=1
        elif nm in("ML0","ML1","ML2"): O=one(n,"molino"+nm[2])
        elif nm in("MADERA","TEJADO","TABLERO","HUECO","PIEDRA","SOGAS_SANT","CAMPANAS_SANT","TIRAS_SANT"): O=one(n,"santuario")
        elif nm in("TIRAS_CUERPO","CAMPANAS_CUERPO","TABLILLAS"): O=np.where((x>0)[:,None],one(n,"flancoL"),one(n,"flancoR"))
        elif nm in("ESTACAS","HIERROS","SOGAS_ESTACA","SELLOS"): dd=np.stack([np.linalg.norm(a-p,axis=1) for p in EP]).argmin(0); O=np.eye(len(NB))[[ix["estaca%d"%k] for k in dd]]
        elif nm in("MANTA","SOGAS_CUERPO","FLECOS"): O=cp(a,6,TR)
        elif nm in("HOJAS","HONGOS","TALLOS","FLORES","HIERBA"): l=comp(o.data); u,inv=np.unique(l,return_inverse=True); c=np.stack([np.bincount(inv,a[:,k])/np.bincount(inv) for k in range(3)],1); O=cp(c)[inv]
        else: O=cp(a)
        m=np.argsort(-O,1)[:,4:]; np.put_along_axis(O,m,0,1); O/=np.maximum(O.sum(1,keepdims=True),1e-6); o.vertex_groups.clear()
        for i in np.nonzero(O.max(0)>.004)[0]:
            G=o.vertex_groups.new(name=NB[i]); w=np.round(O[:,i],3)
            for val in np.unique(w[w>.004]): G.add(np.nonzero(w==val)[0].tolist(),float(val),"REPLACE")
        o.modifiers.clear(); md=o.modifiers.new("Rig","ARMATURE"); md.object=sk; o.parent=sk
    return int(bad.sum())
# ---------------- ANIMACIÓN ----------------
FPS=30
def K(t,ks):
    """claves suaves [(t,v),...]"""
    if t<=ks[0][0]: return ks[0][1]
    for (a,x),(b_,y) in zip(ks,ks[1:]):
        if t<=b_: u=(t-a)/(b_-a); u=u*u*(3-2*u); return x+(y-x)*u
    return ks[-1][1]
S_=lambda t,T,k=1,f=0:math.sin(2*math.pi*(k*t/T+f))
def paso(ph,L,alt,duty):
    """trayectoria de una pezuña: (adelante, altura, giro)"""
    ph%=1
    if ph<duty: u=ph/duty; return L*(.5-u),0,0
    u=(ph-duty)/(1-duty); e=u*u*(3-2*u); return L*(-.5+e),alt*math.sin(math.pi*u)**.9,math.sin(math.pi*u)*(1-.6*u)
CTRL=["cuerpo","pelvis","lomo","pecho","cuello","cabeza","mandibula","orejaL","orejaR","cola1","cola2","cola3","cola4","santuario","ik_dL","ik_dR","ik_tL","ik_tR"]
PIES={"dL":(.70,-1.21,.33),"dR":(-.70,-1.21,.33),"tL":(.70,1.90,.33),"tR":(-.70,1.90,.33)}
def base(): return dict(loc={}, rot={})
def P_(p,n,pitch=0,yaw=0,roll=0): p["rot"][n]=(pitch,yaw,roll)
def gira(p,ang,piv):
    """inclina todo el cuerpo alrededor de un punto"""
    c=Vector((0,.3,2.8)); q=Vector(piv); M=Matrix.Rotation(R(ang),3,"X"); l=Vector(p["loc"].get("cuerpo",(0,0,0))); p["loc"]["cuerpo"]=tuple(l+(q+M@(c-q))-c); r=p["rot"].get("cuerpo",(0,0,0)); P_(p,"cuerpo",r[0]+ang,r[1],r[2])
def cola(p,t,T,am=1,k=1):
    for i in range(4): P_(p,"cola%d"%(i+1),am*3*S_(t,T,k,.1*i),0,am*(5+3*i)*S_(t,T,k,-.12*i))
def orejas(p,a,b_): P_(p,"orejaL",0,-a,b_); P_(p,"orejaR",0,a,-b_)
def reposo(t,T):
    p=base(); r=S_(t,T,2); p["loc"]["cuerpo"]=(.02*S_(t,T),0,.022*r-.01); P_(p,"pecho",-.8*r); P_(p,"cuello",3+1.6*S_(t,T,2,-.12),3*S_(t,T),0); P_(p,"cabeza",2+1.5*S_(t,T,2,-.2),4*S_(t,T,1,-.05),1.5*S_(t,T,1,.2)); P_(p,"mandibula",1.5+1.5*S_(t,T,2)); P_(p,"santuario",.5*r,0,.8*S_(t,T,1,.1)); cola(p,t,T); orejas(p,5*max(0,S_(t,T,3)),0); return p
def andar(t,T):
    p=base(); u=t/T
    for k,f in(("tL",0),("dL",.25),("tR",.5),("dR",.75)): y,z,g=paso(u+f,1.25,.34,.66); p["loc"]["ik_"+k]=(0,-y,z); P_(p,"ik_"+k,38*g)
    p["loc"]["cuerpo"]=(.07*S_(t,T,1,.12),0,.045*S_(t,T,2,.1)-.09); P_(p,"cuerpo",1.0*S_(t,T,2),1.5*S_(t,T,1,.1),2.0*S_(t,T,1,.15)); P_(p,"pelvis",0,2.5*S_(t,T,1,.05),2*S_(t,T,1)); P_(p,"pecho",0,-2.5*S_(t,T,1,.05),-1.5*S_(t,T,1)); P_(p,"cuello",6+3*S_(t,T,2,.15),2*S_(t,T)); P_(p,"cabeza",3+3*S_(t,T,2,.05),0,2*S_(t,T,1,.3)); P_(p,"santuario",1.5*S_(t,T,2,-.1),0,3.0*S_(t,T,1,-.05)); cola(p,t,T,1.3); return p
def aviso_embestida(t,T):
    p=base(); lo=K(t,[(0,0),(.4,1),(T,1)]); 
    p["loc"]["cuerpo"]=(0,.22*lo+.05*S_(t,.8)*lo,-.16*lo); P_(p,"cuerpo",3*lo); P_(p,"cuello",11*lo+2*S_(t,.8)); P_(p,"cabeza",13*lo,0,3*S_(t,.8,1,.2)*lo); P_(p,"mandibula",6*lo)
    for q in(0,1): # rasca el suelo dos veces
        a=.35+q*.62; v=t-a
        if 0<=v<=.6: y=K(v,[(0,0),(.20,-.42),(.46,.46),(.6,0)]); z=K(v,[(0,0),(.12,.42),(.24,.05),(.44,.03),(.52,.14),(.6,0)]); p["loc"]["ik_dR"]=(0,y,z); P_(p,"ik_dR",K(v,[(0,0),(.12,45),(.24,-8),(.44,32),(.6,0)]))
    P_(p,"santuario",3*S_(t,.31)*lo,0,3.5*S_(t,.31,1,.25)*lo); cola(p,t,.8,1.8); orejas(p,-14*lo,-10*lo); return p
def embestida(t,T):
    p=base(); u=t/T
    for k,f in(("tL",0),("tR",.10),("dL",.50),("dR",.61)): y,z,g=paso(u+f,2.05,.55,.42); p["loc"]["ik_"+k]=(0,-y,z); P_(p,"ik_"+k,62*g)
    p["loc"]["cuerpo"]=(0,0,.13*S_(t,T,1,.32)-.20); P_(p,"cuerpo",5*S_(t,T,1,.07)+2); P_(p,"pelvis",-5*S_(t,T,1,.05)); P_(p,"pecho",3*S_(t,T,1,.1)); P_(p,"cuello",4-4*S_(t,T,1,.1)); P_(p,"cabeza",11-4*S_(t,T,1,.0)); P_(p,"mandibula",9); P_(p,"santuario",5*S_(t,T,1,-.15),0,3*S_(t,T*2,1)); 
    for i in range(4): P_(p,"cola%d"%(i+1),(34,16,8,4)[i]+6*S_(t,T,1,-.12*i))
    orejas(p,-20,-14); return p
def aturdido(t,T):
    p=base(); e=1; p["loc"]["cuerpo"]=(.14*S_(t,T)*e,.05,-.24+.03*S_(t,T,2)); P_(p,"cuerpo",2,0,3.5*S_(t,T,1,.1)); P_(p,"cuello",13+4*S_(t,T,2),12*S_(t,T,1,.05)); P_(p,"cabeza",6+4*S_(t,T,2,.2),6*S_(t,T),12*S_(t,T,1,.2)); P_(p,"mandibula",13+3*S_(t,T,2)); P_(p,"santuario",0,0,6*S_(t,T,1,-.05)); cola(p,t,T,.6); orejas(p,-10,18)
    for k,x in(("dL",.16),("dR",-.16),("tL",.10),("tR",-.10)): p["loc"]["ik_"+k]=(x,0,0)
    return p
def cornada(t,T):
    p=base(); q=[(0,0),(.55,1),(.74,-1),(.95,-.85),(T,0)]; s=K(t,q); up=K(t,[(0,0),(.55,1),(.74,-.9),(.95,-.7),(T,0)]); f=K(t,[(0,0),(.55,-.35),(.74,.55),(1.0,.45),(T,0)])
    p["loc"]["cuerpo"]=(-.18*s,-f*.8,-.14*max(up,0)); P_(p,"cuerpo",3*up,6*s,-4*s); P_(p,"pecho",2*up,8*s,-3*s); P_(p,"cuello",13*up,24*s,-6*s); P_(p,"cabeza",12*up,14*s,-26*s); P_(p,"mandibula",K(t,[(0,0),(.55,4),(.74,16),(T,0)])); P_(p,"santuario",-4*up,0,7*s); st=K(t,[(0,0),(.50,0),(.74,1),(1.1,1),(T,0)]); p["loc"]["ik_dL"]=(0,-.55*st,.30*math.sin(math.pi*min(max((t-.50)/.24,0),1))+.22*math.sin(math.pi*min(max((t-1.1)/(T-1.1),0),1))); cola(p,t,T/2,2); orejas(p,-15,-8); return p
def pisoton(t,T):
    p=base(); a=K(t,[(0,0),(.25,-.10),(.85,1),(1.02,1.02),(1.17,-.10),(1.45,-.04),(T,0)]); ag=K(t,[(0,0),(.25,1),(.5,.2),(1.02,0),(1.17,1.1),(1.5,.4),(T,0)]); p["loc"]["cuerpo"]=(0,.10*max(a,0),-.22*ag); gira(p,-33*a,(0,1.75,1.5)); P_(p,"pelvis",9*max(a,0)); P_(p,"pecho",-5*a); P_(p,"cuello",K(t,[(0,0),(.25,12),(.85,-6),(1.02,-10),(1.17,9),(1.5,5),(T,0)])); P_(p,"cabeza",K(t,[(0,0),(.85,16),(1.02,20),(1.17,-6),(T,0)])); P_(p,"mandibula",K(t,[(0,0),(.6,16),(1.17,18),(T,0)]))
    for k,s in(("dL",1),("dR",-1)):
        h=max(a,0); p["loc"]["ik_"+k]=(0,-.05*h+.62*h,2.05*h+.0) ; P_(p,"ik_"+k,62*h*(1+.12*s*S_(t,.5)))
    P_(p,"santuario",K(t,[(0,0),(.85,7),(1.17,-6),(1.32,8),(1.5,-3),(T,0)])); cola(p,t,T/2,1.5); orejas(p,-12,-12); return p
def coz(t,T):
    p=base(); lk=K(t,[(0,0),(.40,1),(.62,.9),(.85,0),(T,0)]); a=K(t,[(0,0),(.55,-.12),(.78,1),(.88,1),(1.10,-.05),(T,0)]); p["loc"]["cuerpo"]=(0,0,-.10*lk); gira(p,17*a,(0,-1.2,1.4)); P_(p,"pelvis",-8*max(a,0)); P_(p,"pecho",0,10*lk); P_(p,"cuello",6*lk-7*max(a,0),30*lk); P_(p,"cabeza",4-8*max(a,0),34*lk,6*lk); P_(p,"santuario",-9*a)
    e=K(t,[(0,0),(.56,0),(.68,.35),(.80,1),(.88,1),(1.04,.25),(1.12,0),(T,0)]); g=K(t,[(0,0),(.56,0),(.68,1),(.80,.55),(.88,.5),(1.04,.6),(1.12,0),(T,0)])
    for k,s in(("tL",0),("tR",.02)): p["loc"]["ik_"+k]=(0,1.35*e-.25*(g if e<.4 else 0),1.55*max(e,g*.45)); P_(p,"ik_"+k,78*g+30*e)
    for i in range(4): P_(p,"cola%d"%(i+1),(28,14,8,4)[i]*max(a,0))
    orejas(p,-16,-10); return p
def bramido(t,T):
    p=base(); i=K(t,[(0,0),(.75,1),(1.0,1),(1.2,0),(T,0)]); r=K(t,[(0,0),(1.0,0),(1.22,1),(2.2,1),(T,0)]); v=r*math.sin(t*58)*1.0
    p["loc"]["cuerpo"]=(.012*v,.26*i-.30*r,.10*i-.20*r); P_(p,"cuerpo",-5*i+4*r); P_(p,"pecho",-6*i+3*r,0,.5*v); P_(p,"cuello",-14*i+8*r+.8*v); P_(p,"cabeza",16*i-20*r,.7*v,1.0*v); P_(p,"mandibula",4*i+30*r+1.5*v); P_(p,"santuario",3*v,0,3*r*math.sin(t*41))
    for k,x in(("dL",.14),("dR",-.14)): p["loc"]["ik_"+k]=(x*max(i,r),-.10*r,0)
    cola(p,t,.65,1+2*r); orejas(p,-22*r,10*r); return p
def golpe(t,T):
    p=base(); a=K(t,[(0,0),(.10,1),(.24,.7),(T,0)]); p["loc"]["cuerpo"]=(.10*a,.20*a,-.10*a); P_(p,"cuerpo",-3*a,3*a,-5*a); P_(p,"cuello",-10*a,-12*a); P_(p,"cabeza",-12*a,-8*a,12*a); P_(p,"mandibula",18*a); P_(p,"santuario",-6*a,0,-10*a+4*S_(t,.18)*a); cola(p,t,T,2); orejas(p,-20*a,0); return p
def echado(p,a,b_,t,T):
    """a: patas de delante dobladas, b_: patas de atrás dobladas (0..1)"""
    p["loc"]["cuerpo"]=(0,.0,-1.42*(a+b_)/2); ang=math.degrees(math.atan2(1.42*(a-b_),3.0)); P_(p,"cuerpo",ang)
    for k in("dL","dR"): s=1 if k=="dL" else -1; p["loc"]["ik_"+k]=(.10*s*a,.52*a,-.10*a); P_(p,"ik_"+k,84*a)
    for k in("tL","tR"): s=1 if k=="tL" else -1; p["loc"]["ik_"+k]=(.30*s*b_,-.55*b_,-.06*b_); P_(p,"ik_"+k,-10*b_)
def liberado(t,T):
    p=base(); tr=K(t,[(0,0),(.4,1),(2.0,1),(2.6,0),(T,0)]); v=tr*math.sin(t*47); a=K(t,[(0,0),(2.5,0),(3.5,1),(T,1)]); b_=K(t,[(0,0),(2.85,0),(4.2,1),(T,1)]); echado(p,a,b_,t,T); up=K(t,[(0,0),(.5,1),(1.8,1.1),(2.6,0),(T,0)]); l=p["loc"]["cuerpo"]; p["loc"]["cuerpo"]=(l[0]+.012*v,l[1]+.12*up,l[2]+.08*up); P_(p,"pecho",-4*up,0,.5*v); P_(p,"cuello",-16*up+.6*v+K(t,[(0,0),(2.4,-4),(3.1,-32),(3.6,-32),(4.4,-18),(T,-16)]),K(t,[(0,0),(4.4,0),(T,12)])); P_(p,"cabeza",-14*up+.8*v+K(t,[(0,0),(3.5,0),(T,5)]),0,1.0*v); P_(p,"mandibula",22*up+v); P_(p,"santuario",2.5*v,0,3*v); cola(p,t,1.2,1+tr); orejas(p,-16*tr+10*K(t,[(0,0),(4,0),(T,1)]),8*K(t,[(0,0),(4,0),(T,1)])); return p
def tumbado(t,T):
    p=base(); echado(p,1,1,t,T); r=S_(t,T,2); l=p["loc"]["cuerpo"]; p["loc"]["cuerpo"]=(0,0,l[2]+.02*r); P_(p,"pecho",-1.0*r); P_(p,"cuello",-16+1.6*S_(t,T,2,-.12),12+3*S_(t,T)); P_(p,"cabeza",5+1.5*S_(t,T,2,-.2),3*S_(t,T,1,.1)); P_(p,"mandibula",1.5+1.5*S_(t,T,4)); P_(p,"santuario",.4*r); cola(p,t,T,1.2,1); orejas(p,10+8*max(0,S_(t,T,3)),8); return p
def dormido(t,T):
    p=base(); echado(p,1,1,t,T); r=S_(t,T,1); l=p["loc"]["cuerpo"]; p["loc"]["cuerpo"]=(0,0,l[2]+.035*r); P_(p,"pecho",-1.8*r); P_(p,"cuello",-4.5+1.2*S_(t,T,1,-.12),16); P_(p,"cabeza",-8+1.0*S_(t,T,1,-.2),14,7); P_(p,"mandibula",1+1.5*max(r,0)); P_(p,"santuario",.7*r); cola(p,t,T,.35,1); orejas(p,4*max(0,S_(t,T,1,.4))**6,14); return p
def despertar(t,T):
    p=base(); b_=1-K(t,[(0,0),(1.0,0),(1.75,1),(T,1)]); a=1-K(t,[(0,0),(1.45,0),(2.25,1),(T,1)]); echado(p,a,b_,t,T); h=K(t,[(0,0),(.35,1),(1.2,.9),(2.3,0),(T,0)]); q=1-K(t,[(0,0),(.5,1),(T,1)]); sac=K(t,[(0,0),(2.35,0),(2.55,1),(3.1,1),(T,0)])*math.sin(t*26)
    P_(p,"cuello",-4.5*q-14*h-34*max(a-b_,0)+3*(1-q)*(1-h)+K(t,[(0,0),(2.2,0),(2.5,9),(3.2,4),(T,0)]),16*q+5*sac); P_(p,"cabeza",-8*q+10*h+2*(1-q),14*q+4*sac,7*q+13*sac); P_(p,"mandibula",1+10*K(t,[(0,0),(.4,1),(1.4,.4),(2.6,1.3),(T,.2)])); P_(p,"pecho",0,3*sac,3*sac); P_(p,"santuario",3*h,0,-9*sac); cola(p,t,1.2,1.6); orejas(p,-14*(1-q),-6*(1-q)+14*q); return p
def trote(t,T):
    p=base(); u=t/T
    for k,f in(("tL",0),("dR",.04),("tR",.5),("dL",.54)): y,z,g=paso(u+f,1.95,.46,.48); p["loc"]["ik_"+k]=(0,-y,z); P_(p,"ik_"+k,54*g)
    p["loc"]["cuerpo"]=(.04*S_(t,T,1,.12),0,.085*S_(t,T,2,.32)-.13); P_(p,"cuerpo",1.4*S_(t,T,2)+1,1.5*S_(t,T,1,.1),1.6*S_(t,T,1,.15)); P_(p,"pelvis",0,3*S_(t,T,1,.05),2*S_(t,T,1)); P_(p,"pecho",0,-3*S_(t,T,1,.05),-1.5*S_(t,T,1)); P_(p,"cuello",9+3*S_(t,T,2,.15),2*S_(t,T)); P_(p,"cabeza",7+3*S_(t,T,2,.05),0,2*S_(t,T,1,.3)); P_(p,"mandibula",5); P_(p,"santuario",3*S_(t,T,2,-.1),0,3.5*S_(t,T,1,-.05)); cola(p,t,T,1.6); orejas(p,-12,-8); return p
def frenazo(t,T):
    p=base(); a=K(t,[(0,1),(.25,1.2),(.75,.7),(T,0)]); p["loc"]["cuerpo"]=(0,.45*a,-.36*a); gira(p,-7*a,(0,1.7,.4)); P_(p,"cuello",-6*a+8*S_(t,T)*a); P_(p,"cabeza",-4*a,0,8*S_(t,.5)*a*.6); P_(p,"mandibula",12*a); P_(p,"santuario",10*a*math.cos(t*9)*K(t,[(0,1),(T,.1)]))
    for k,s_ in(("dL",1),("dR",-1)): p["loc"]["ik_"+k]=(.10*s_*a,-.62*a,.02); P_(p,"ik_"+k,-14*a)
    for k,s_ in(("tL",1),("tR",-1)): p["loc"]["ik_"+k]=(.14*s_*a,-.40*a,.0)
    cola(p,t,.6,2); orejas(p,-10,-6); return p
def derribado(t,T):
    p=base(); a=K(t,[(0,0),(.42,1.08),(.60,.97),(T,1)]); g=K(t,[(0,0),(.12,1),(.5,.3),(T,0)]); echado(p,a,0,t,T); l=p["loc"]["cuerpo"]; p["loc"]["cuerpo"]=(.18*g,l[1]+.1*g,l[2]); P_(p,"cuello",-22*g-33*a,-14*g); P_(p,"cabeza",-16*g-6*a,-10*g,16*g); P_(p,"mandibula",24*g+12*a); P_(p,"santuario",-10*g+K(t,[(0,0),(.42,0),(.52,9),(.72,-4),(T,0)]),0,8*g); cola(p,t,T,2); orejas(p,-18*g-8,12*a); return p
def rendido(t,T):
    p=base(); r=S_(t,T,2); echado(p,1,0,t,T); l=p["loc"]["cuerpo"]; p["loc"]["cuerpo"]=(.05*S_(t,T),l[1],l[2]+.035*r); P_(p,"pecho",-1.6*r); P_(p,"cuello",-33+3*S_(t,T,2,-.1),7*S_(t,T,1,.05)); P_(p,"cabeza",-6+3*S_(t,T,2,-.2),3*S_(t,T),7*S_(t,T,1,.2)); P_(p,"mandibula",12+5*r); P_(p,"santuario",1.2*r,0,3*S_(t,T,1,-.05)); cola(p,t,T,.6); orejas(p,-8,12); return p
def alzarse(t,T):
    p=base(); a=1-K(t,[(0,0),(.15,0),(.75,1),(T,1)]); s_=K(t,[(0,0),(.6,0),(.75,1),(T,0)])*math.sin(t*27); echado(p,a,0,t,T); P_(p,"cuello",-33*a+10*(1-a)*K(t,[(0,1),(T,.2)]),5*s_); P_(p,"cabeza",-4*a,0,14*s_); P_(p,"mandibula",12); P_(p,"santuario",6*a*(1-a)*4,0,-8*s_); cola(p,t,T,2); orejas(p,-12,0); return p
CLIPS=[(reposo,4.0),(andar,1.9),(aviso_embestida,1.7),(embestida,.62),(aturdido,2.4),(cornada,1.5),(pisoton,1.9),(coz,1.45),(bramido,2.7),(golpe,.55),(liberado,5.6),(tumbado,5.0),(dormido,6.0),(despertar,3.6),(trote,.96),(frenazo,1.15),(derribado,.9),(rendido,2.6),(alzarse,1.15)]
def pon(sk,p):
    for n in CTRL:
        pb=sk.pose.bones[n]; B=sk.data.bones[n].matrix_local.to_3x3(); Bi=B.inverted(); pi,ya,ro=p["rot"].get(n,(0,0,0)); M=(Matrix.Rotation(R(ya),3,"Z")@Matrix.Rotation(R(pi),3,"X")@Matrix.Rotation(R(ro),3,"Y")); pb.rotation_mode="QUATERNION"; q=(Bi@M@B).to_quaternion()
        if q.dot(pb.rotation_quaternion)<0: q.negate()
        pb.rotation_quaternion=q; pb.location=Bi@Vector(p["loc"].get(n,(0,0,0)))
def animar():
    sk=bpy.data.objects["BUEY_RIG"]; sk.animation_data_create(); bpy.context.scene.render.fps=FPS
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    for f,T in CLIPS:
        ac=bpy.data.actions.new(f.__name__); ac.use_fake_user=True; sk.animation_data.action=ac; N=round(T*FPS)
        for i in range(N+1):
            pon(sk,f(min(i/FPS,T) if i<N else T,T))
            for n in CTRL: pb=sk.pose.bones[n]; pb.keyframe_insert("rotation_quaternion",frame=i); pb.keyframe_insert("location",frame=i)
    return [a.name for a in bpy.data.actions]
def foto_poses(n,L,**k):
    """una captura por clip en su momento clave"""
    sk=bpy.data.objects["BUEY_RIG"]; sk.animation_data_create(); ac=sk.animation_data.action; sk.animation_data.action=None; V_=[]; import os as _o
    F=dict((f.__name__,(f,T)) for f,T in CLIPS); out=[]; w,h=700,560
    for i,(c,t,az) in enumerate(L):
        f,T=F[c]; pon(sk,f(t,T)); bpy.context.view_layer.update(); p=vk.shot("_t%d"%i,az=az,el=5,dist=26,target=(0,-.4,2.9),lens=70,w=w,h=h,samples=12); im=bpy.data.images.load(p,check_existing=False); a=np.empty(w*h*4,dtype="f"); im.pixels.foreach_get(a); out.append(a.reshape(h,w,4)); bpy.data.images.remove(im); os.remove(p)
    rw=[np.concatenate(out[i:i+4],1) for i in range(0,len(out),4)][::-1]; a=np.concatenate(rw,0); im=bpy.data.images.new("_s",a.shape[1],a.shape[0]); im.pixels.foreach_set(a.ravel()); im.filepath_raw=vk.ROOT+"/capturas/"+n+".png"; im.file_format="PNG"; im.save(); bpy.data.images.remove(im); pon(sk,base()); sk.animation_data.action=ac

def suelo():
    """altura mínima del morro en cada clip"""
    sk=bpy.data.objects["BUEY_RIG"]; ac=sk.animation_data.action; sk.animation_data.action=None; o={}
    for f,T in CLIPS:
        z=9
        for i in range(0,round(T*FPS)+1,2): pon(sk,f(i/FPS,T)); bpy.context.view_layer.update(); z=min(z,sk.pose.bones["cabeza"].tail.z,sk.pose.bones["mandibula"].tail.z)
        o[f.__name__]=round(z,2)
    pon(sk,base()); sk.animation_data.action=ac; return o
GR={"pelo":["PELO_CUERPO","CRIN","FLEQUILLO","BARBA","MEJILLAS","PELO_COLA"],"pelofino":["PELO_HEBRAS","PELO_FINO","PELO_CARA","PELO_PATAS","PELO_CASCOS","PELO_OREJAS","BIGOTES"],"cuerpo":["BUEY","CUERNOS","OREJAS","PARPADOS","PEZUNAS","ARGOLLA","SOGA_NARIZ","COLA","CUERDAS_CUERNO","CAMPANAS_CUERNO","TIRAS_CUERNO","OJOS"],"santuario":["MADERA","TEJADO","TABLERO","HUECO","PIEDRA","SOGAS_SANT","CAMPANAS_SANT","TIRAS_SANT","ML0","ML1","ML2","SOGAS_CUERPO","FLECOS","TIRAS_CUERPO","CAMPANAS_CUERPO","TABLILLAS"],"manta":["MANTA"],"verde":["MUSGO","HIERBA","HOJAS","TALLOS","ENREDADERA","HONGOS"],"flores":["FLORES"]}
def exportar():
    sk=bpy.data.objects["BUEY_RIG"]; vk.kill("X_"); cE=vk.col("Export"); cE.hide_viewport=False; cE.hide_render=False
    for lc in bpy.context.view_layer.layer_collection.children:
        if lc.name=="Export": lc.exclude=False; lc.hide_viewport=False
    def flat_(n,im=None):
        m=bpy.data.materials.get(n) or bpy.data.materials.new(n); m.use_nodes=True; T=m.node_tree; T.nodes.clear(); b=T.nodes.new("ShaderNodeBsdfPrincipled"); o=T.nodes.new("ShaderNodeOutputMaterial"); T.links.new(b.outputs[0],o.inputs[0]); b.inputs["Roughness"].default_value=1
        if im: i=T.nodes.new("ShaderNodeTexImage"); i.image=im; T.links.new(i.outputs[0],b.inputs["Base Color"])
        else: c=T.nodes.new("ShaderNodeVertexColor"); c.layer_name="Col"; T.links.new(c.outputs[0],b.inputs["Base Color"])
        m.use_backface_culling=False; return m
    mc,mm=flat_("x_color"),flat_("x_manta",bpy.data.images["manta"])
    def copia(o,nm,mk=None):
        c=o.copy(); c.data=o.data.copy(); c.name="X_"+nm; vk.put(c,"Export"); me=c.data; me.materials.clear(); me.materials.append(mm if o.name=="MANTA" else mc); me.polygons.foreach_set("material_index",[0]*len(me.polygons))
        for a in list(me.attributes):
            if a.name in("tono","punta","grieta","calor","borde","arco","cana","morro","trufa","arruga","ojera","surco","talla","iris","pupila"): me.attributes.remove(a)
        for l in list(me.uv_layers):
            if l.name!="UV": me.uv_layers.remove(l)
        if not me.uv_layers: me.uv_layers.new(name="UV")
        me.color_attributes.active_color=me.color_attributes["Col"]
        if mk is not None:
            bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not mk[v.index]],context="VERTS"); bm.to_mesh(me); bm.free()
        return c
    J=[]
    for g,L in GR.items(): J.append(join("X_"+g,[copia(bpy.data.objects[n],g+n) for n in L],"Export"))
    EP=[np.array(sup(c,d_)) for c,d_,_ in EST]
    def isla(o):
        me=o.data; a=cos(me); return np.stack([np.linalg.norm(a-p,axis=1) for p in EP]).argmin(0)
    for k in range(3): J.append(join("X_maldicion%d"%k,[copia(bpy.data.objects[n],"m%d%s"%(k,n),isla(bpy.data.objects[n])==k) for n in("COSTRA","ESTACAS","HIERROS","SOGAS_ESTACA","SELLOS")],"Export"))
    for j in J: j.name=j.name.replace("X_","") if False else j.name; j.data.name=j.name
    solo(J[0],*J[1:],sk); f=os.path.join(vk.ROOT,"export","jefe_buey.glb")
    with bpy.context.temp_override(**ctx()):
        bpy.ops.export_scene.gltf(filepath=f,use_selection=True,export_format="GLB",export_image_format="JPEG",export_image_quality=88,export_vertex_color="ACTIVE",export_all_vertex_colors=False,export_attributes=True,export_animations=True,export_animation_mode="ACTIONS",export_force_sampling=True,export_optimize_animation_size=True,export_def_bones=True,export_skins=True,export_morph=True,export_morph_normal=True,export_yup=True)
    t={j.name:sum(len(p.vertices)-2 for p in j.data.polygons) for j in J}; bpy.data.collections["Export"].hide_viewport=True; bpy.data.collections["Export"].hide_render=True
    return os.path.getsize(f)//1024,t,sum(t.values())
