
"""Animaciones del protagonista. Se define la espada, los pies y la cadera; brazos y piernas se resuelven solos."""
import bpy, math, os, numpy as np
from mathutils import Vector as V, Matrix as M, Quaternion as Q
import vk
R=math.radians; FPS=60
RX=lambda a:M.Rotation(R(a),3,"X"); RY=lambda a:M.Rotation(R(a),3,"Y"); RZ=lambda a:M.Rotation(R(a),3,"Z")
def eul(p): return RZ(p[1])@RX(p[0])@RY(p[2])   # cabeceo (+ hacia delante), giro (+ a su izquierda), ladeo
def marco(a,b):
    """base ortonormal con a como eje principal y b lo más cerca posible"""
    a=V(a).normalized(); b=V(b); b=(b-a*b.dot(a)); b=b.normalized() if b.length>1e-5 else a.orthogonal().normalized(); return M((a,b,a.cross(b))).transposed()
class Rig:
    def __init__(s):
        s.o=bpy.data.objects["ESQUELETO"]; B=s.o.data.bones; s.m={b.name:b.matrix_local.copy() for b in B}; s.par={b.name:(b.parent.name if b.parent else None) for b in B}; s.h={b.name:V(b.head_local) for b in B}; s.t={b.name:V(b.tail_local) for b in B}
        s.dedos={}
        for S,k in(("L",1),("R",-1)):
            w=s.h["hand."+S]; kn=[s.h[f+"1."+S] for f in("index","middle","ring","pinky")]; c=sum(kn,V())/4; h=(c-w).normalized(); kk=(kn[0]-kn[3]); kk=(kk-h*kk.dot(h)).normalized(); n=h.cross(kk); n=n if n.x*k<0 else -n
            s.dedos[S]=dict(w=w,h=h,k=kk,n=n,g=w.lerp(c,.80)+n*.030,ax=h.cross(n))
        A=V((.165,-.150,1.118)); X=(V((.245,.52,.855))-A).normalized(); Z=(V((0,0,-1))-X*X.dot(V((0,0,-1)))).normalized(); s.wA,s.wX,s.wE=A,X,-Z
        s.usa=[b.name for b in B if b.name.split(".")[0].rstrip("123") in("hips","spine","chest","neck","head","shoulder","upperarm","forearm","hand","thigh","shin","foot","toe","index","middle","ring","pinky","thumb")]+["arma"]
    def ik(s,W,D,a,b_,S,T,pole,Dp):
        """dos huesos hacia T; el codo o la rodilla apunta a pole"""
        ha,hb,tb=s.h[a],s.h[b_],s.t[b_]; l1=(hb-ha).length; l2=(tb-hb).length; v=T-S; d=min(max(v.length,abs(l1-l2)+.01),(l1+l2)*.998); u=v.normalized(); x=(l1*l1-l2*l2+d*d)/(2*d); hh=math.sqrt(max(l1*l1-x*x,0)); p=V(pole); p=p-u*p.dot(u); p=p.normalized() if p.length>1e-4 else u.orthogonal(); J=S+u*x+p*hh; T2=S+u*d
        r=(tb-ha).normalized(); rp=(hb-ha)-r*(hb-ha).dot(r); rp=rp if rp.length>.004 else V((0,-1,0)) if "thigh" in a else V((0,1,0)); 
        rn=(hb-ha).cross(rp); nn=(J-S).cross(p)
        D[a]=marco(J-S,nn)@marco(hb-ha,rn).transposed(); D[b_]=marco(T2-J,nn)@marco(tb-hb,rn).transposed(); return J,T2
    def pose(s,p):
        """devuelve {hueso: matriz} en el espacio del esqueleto"""
        D={}; W={}; ry=RZ(p["ry"]); off=ry@V(p["hip"]); m3=lambda n:s.m[n].to_3x3()
        def pone(n,rot,pos): D[n]=rot; W[n]=M.Translation(pos)@(rot@m3(n)).to_4x4()
        def sigue(n,rot=None):
            q=s.par[n]; pos=W[q]@s.m[q].inverted()@s.h[n]; pone(n,D[q]@rot if rot else D[q],pos)
        pone("root",M.Identity(3),V()); pone("hips",ry@eul(p["hr"]),s.h["hips"]*1+off if not p["ry"] else ry@s.h["hips"]+off)
        sp=p["sp"]; sigue("spine",eul([x*.5 for x in sp])); sigue("chest",eul([x*.5 for x in sp])); hd=p["hd"]; sigue("neck",eul([x*.4 for x in hd])); sigue("head",eul([x*.6 for x in hd]))
        cf=W["chest"]@s.m["chest"].inverted()
        esp=lambda v:(cf@V(v)) if p["cf"]>.5 else (ry@V(v)+off)
        esd=lambda v:(cf.to_3x3()@V(v)) if p["cf"]>.5 else (ry@V(v))
        # espada: libre, o en la vaina deslizada "so" metros hacia fuera
        G=ry.to_quaternion()@(marco(p["d"],p["e"])@marco(s.wX,s.wE).transposed()).to_quaternion() if p["cf"]<.5 else (cf.to_3x3()@marco(p["d"],p["e"])@marco(s.wX,s.wE).transposed()).to_quaternion(); g=esp(p["P"])
        Hq=D["hips"].to_quaternion(); hg=W["hips"]@s.m["hips"].inverted()@(s.wA-s.wX*(.055+p["so"]))
        if p["sh"]>0: 
            if G.dot(Hq)<0: Hq.negate()
            G=G.slerp(Hq,p["sh"]); g=g.lerp(hg,p["sh"])
        Gm=G.to_matrix(); wd,we=Gm@s.wX,Gm@s.wE; pone("arma",Gm,g+wd*.055)
        for S,k in(("L",1),("R",-1)):
            f=s.dedos[S]; base=marco(f["k"],f["h"]); fr=p["F"+S]; free=esp(fr[0]); FM=(M.Identity(3) if p["cf"]<.5 else cf.to_3x3()); FQ=((ry if p["cf"]<.5 else FM)@marco(fr[1],fr[2])@marco(f["h"],f["n"]).transposed()).to_quaternion(); fw=free
            gp=g if S=="R" else g-wd*.135; w=p["g"+S]; ee=we.copy(); GQ=(marco(wd,ee)@base.transposed()).to_quaternion(); gw=gp-GQ.to_matrix()@(f["g"]-f["w"])
            if GQ.dot(FQ)<0: GQ.negate()
            HQ=FQ.slerp(GQ,w); T=fw.lerp(gw,w); HM=HQ.to_matrix()
            sh="shoulder."+S; q=s.par[sh]; ps=W[q]@s.m[q].inverted()@s.h[sh]; r0=(D["chest"]@(s.h["upperarm."+S]-s.h[sh])).normalized(); r1=(T-ps).normalized(); al=V(r0).rotation_difference(V(r1)); ax,an=al.to_axis_angle(); pone(sh,M.Rotation(min(an,1.9)*.20,3,ax)@D["chest"],ps); sigue("upperarm."+S); So=W["upperarm."+S].translation.copy()
            J,T2=s.ik(W,D,"upperarm."+S,"forearm."+S,So,T,esd(p["e"+S]),D["chest"]); pone("upperarm."+S,D["upperarm."+S],So); pone("forearm."+S,D["forearm."+S],J); pone("hand."+S,HM,T2)
            c=p["c"+S]; ab=p["ab"+S]
            for i_,n in enumerate(("index","middle","ring","pinky")):
                for j,(a) in enumerate((1.0,1.15,.75)): sigue("%s%d.%s"%(n,j+1,S),M.Rotation(R(c*78*a),3,f["ax"])@(M.Rotation(R((1.5-i_)*ab*(1 if j==0 else 0)*k),3,f["n"])))
            for j in range(3): sigue("thumb%d.%s"%(j+1,S),M.Rotation(R(c*(26,34,40)[j]),3,(f["ax"]*.45+f["h"]*(.8*k)*(-1)).normalized()))
        for S,k in(("L",1),("R",-1)):
            x,y,z,yw,pi=p["f"+S]; F=ry@RZ(yw-17*k); an=s.h["foot."+S]; ba=s.h["toe."+S]-an; he=V((0,.035,-.085)); piv=ba if pi>0 else he; an0=ry@V((x,y,an.z+z)); Fp=F@RX(pi); T=an0+F@piv-Fp@piv
            So=W["hips"]@s.m["hips"].inverted()@s.h["thigh."+S]; fw=(ry@RZ(yw*.6+p["hr"][1]*.4))@V((.16*k+p["kn"]*k,-1,0)); J,T2=s.ik(W,D,"thigh."+S,"shin."+S,So,T,fw,None); pone("thigh."+S,D["thigh."+S],So); pone("shin."+S,D["shin."+S],J); pone("foot."+S,Fp,T2); sigue("toe."+S,RX(-min(max(pi,0),50)*(.85 if z<.03 else .2)))
        return W
    def aplica(s,W,prev):
        for n in s.usa:
            q=s.par[n]; pb=s.o.pose.bones[n]; 
            WQ=W.get(q)
            if WQ is None: # la espada cuelga de la vaina, y la vaina de la cadera
                WQ=W["hips"]@s.m["hips"].inverted()@s.m[q]
            B=(WQ@s.m[q].inverted()@s.m[n]).inverted()@W[n]; r=B.to_quaternion()
            if n in prev and r.dot(prev[n])<0: r.negate()
            prev[n]=r.copy(); pb.rotation_mode="QUATERNION"; pb.rotation_quaternion=r; pb.location=B.translation if n in("hips","arma") else (0,0,0)
# --------- poses ---------
def n_(*a): return tuple(V(a).normalized())
BASE=dict(ry=0,hip=(0,0,0),hr=(0,0,0),sp=(0,0,0),hd=(0,0,0),cf=0,P=(-.05,-.33,1.03),d=n_(.05,-.80,.58),e=n_(0,-.58,-.80),sh=0,so=0,gL=1,gR=1,FL=((.30,-.08,.93),n_(.12,-.25,-1),n_(-1,-.1,-.1)),FR=((-.30,-.08,.93),n_(-.12,-.25,-1),n_(1,-.1,-.1)),eL=(.7,.55,-.5),eR=(-.7,.55,-.5),cL=1,cR=1,abL=0,abR=0,fL=(.13,.24,0,-28,20),fR=(-.11,-.20,0,4,0),kn=0)
def con(b,**k): q=dict(b); q.update(k); return q
CALMA=con(BASE,sh=1,gL=0,gR=0,cL=.28,cR=.28,fL=(.115,.03,0,8,0),fR=(-.115,.02,0,-8,0),FL=((.285,-.06,.90),n_(.05,-.22,-1),n_(-.95,-.2,0)),FR=((-.285,-.06,.90),n_(-.05,-.22,-1),n_(.95,-.2,0)),hd=(6,0,0),eL=(.55,.8,-.2),eR=(-.55,.8,-.2))
GUARDIA=con(BASE,hip=(.0,.03,-.085),hr=(5,-14,0),sp=(5,8,0),hd=(-2,6,0))
EASE={"l":lambda u:u,"io":lambda u:u*u*(3-2*u),"i":lambda u:u*u*u,"o":lambda u:1-(1-u)**3,"oo":lambda u:1-(1-u)**5,"i2":lambda u:u*u}
def mix(a,b,u):
    if isinstance(a,(int,float)): return a+(b-a)*u
    return tuple(mix(x,y,u) for x,y in zip(a,b))
def muestra(ks,t):
    if t<=ks[0][0]: return ks[0][2]
    for (ta,_,a),(tb,ez,b) in zip(ks,ks[1:]):
        if t<=tb:
            u=EASE[ez]((t-ta)/(tb-ta)); q={k:mix(a[k],b[k],u) for k in a if k not in("d","e","cf")}; q["cf"]=b["cf"]
            fa,fb=marco(a["d"],a["e"]).to_quaternion(),marco(b["d"],b["e"]).to_quaternion()
            if fa.dot(fb)<0: fb.negate()
            m=fa.slerp(fb,u).to_matrix(); q["d"]=tuple(m.col[0]); q["e"]=tuple(m.col[1]); return q
    return ks[-1][2]
def claves(ini,*L):
    """cada clave hereda la anterior: (t, suavizado, cambios)"""
    o=[(0,"l",ini)]
    for t,ez,k in L: o.append((t,ez,con(o[-1][2],**k)))
    return o
s2=lambda x:math.sin(2*math.pi*x); c2=lambda x:math.cos(2*math.pi*x)
# ---- bucles ----
def reposo(u): b=s2(u); return con(CALMA,hip=(.012*s2(u+.1),0,-.008+.005*b),sp=(-1.2*b,1.5*s2(u+.2),0),hd=(7+1.5*s2(u-.1),4*s2(u+.3),0),FL=((.285,-.06,.90+.006*b),n_(.05,-.22,-1),n_(-.95,-.2,0)),FR=((-.285,-.06,.90+.006*b),n_(-.05,-.22,-1),n_(.95,-.2,0)))
def guardia(u): b=s2(2*u); g=GUARDIA; return con(g,hip=(.008*s2(u),.03+.010*s2(u+.2),-.085+.010*b),sp=(5-1.0*b,8+1.5*s2(u),0),P=(-.05+.008*s2(u+.1),-.33,1.03+.010*s2(2*u-.12)),d=n_(.05+.03*s2(u+.3),-.80,.58+.03*s2(2*u-.2)))
def pie(u,L0,L1,alto,duty):
    """ciclo de un pie corriendo: (y, z, cabeceo)"""
    u%=1
    if u<duty: k=u/duty; return L0+(L1-L0)*k,0,-14*(1-k)**3*1+34*max(0,(k-.45)/.55)**1.6
    k=(u-duty)/(1-duty); e=k*k*(3-2*k); return L1+(L0-L1)*e,alto*math.sin(math.pi*k**.75)**1.0*(1-.25*k),34+34*math.sin(math.pi*min(k*1.5,1))-(48+0)*e
def correr(u,arma=False):
    yl,zl,pl=pie(u,-.44,.52,.34,.36); yr,zr,pr=pie(u+.5,-.44,.52,.34,.36); a=s2(u+.12); v=.045*c2(2*u-.42)
    p=con(CALMA,cf=1,hip=(.018*s2(u+.05),-.02,-.085+v),hr=(13,-9*a,3*s2(u+.05)),sp=(9,17*a,-2*s2(u)),hd=(-14,-8*a,0),fL=(.07,yl,zl,-3,pl),fR=(-.07,yr,zr,3,pr),cL=.62,cR=.62,kn=-.08)
    k=-a; p["FL"]=((.255-.03*k,-.10-.27*k,1.03+.13*k),n_(-.25,-.80,.15+.5*k),n_(-1,0,-.2)); p["FR"]=((-.255-.03*k,-.10+.27*k,1.03-.13*k),n_(.25,-.80,.15-.5*k),n_(1,0,-.2)); p["eL"]=(.45,.9,-.25); p["eR"]=(-.45,.9,-.25)
    if arma: b=s2(2*u); p.update(sh=0,gR=1,cR=1,P=(-.36-.02*k,.13+.06*k,.98+.012*b),d=n_(-.30-.05*k,.86,-.30+.03*b),e=n_(-.25,-.35,-.9),eR=(-.75,.5,.05)); p["sp"]=(11,-8+10*a,-2); p["hd"]=(-15,14-5*a,0)
    return p
def caer(u): b=s2(u); return con(GUARDIA,hip=(0,0,.0),hr=(8,-10,0),sp=(10,0,3*b),hd=(8,4,0),fL=(.15,.16+.03*b,.20,-8,44),fR=(-.12,-.18-.03*b,.30,6,30),gL=0,cL=.12,abL=7,P=(-.42,-.02,1.28+.02*b),d=n_(-.45,.55,.60),e=n_(-.5,-.7,.3),FL=((.47,-.02,1.36+.03*b),n_(.85,-.1,.30),n_(.1,-.2,-1)),eL=(.3,.8,-.5),eR=(-.4,.8,-.4))
BLOQ=con(GUARDIA,hip=(.0,.07,-.17),hr=(4,-32,0),sp=(4,-6,0),hd=(0,34,0),fL=(.17,-.24,0,2,0),fR=(-.20,.30,0,-52,0),gL=0,cL=.05,abL=6,P=(-.27,.04,1.40),d=n_(.30,-.80,.38),e=n_(-.15,-.45,-.88),FL=((.10,-.50,1.22),n_(-.05,-.22,1),n_(0,-1,-.15)),eL=(.75,.1,-.65),eR=(-.8,.5,.15),kn=.15)
def bloquear(u): a=2*math.pi*u; b=BLOQ; return con(b,hip=(0,.07+.006*s2(2*u),-.17+.006*s2(u)),P=(-.27,.04+.01*s2(u),1.40+.012*s2(u+.2)),FL=((.10+.045*math.cos(a),-.50+.012*s2(2*u),1.22+.045*math.sin(a)),n_(-.05-.12*math.sin(a),-.22,1),n_(.10*math.cos(a),-1,-.15+.10*math.sin(a))))
# ---- acciones ----
def G(**k): return con(GUARDIA,**k)
SACAR=claves(CALMA,(.16,"o",dict(gR=1,gL=0,cR=1,hr=(8,18,0),sp=(8,16,0),hip=(0,0,-.05),FL=((.24,-.13,1.10),n_(-.35,-.7,-.4),n_(-.6,-.1,-.6)),cL=.8)),(.34,"io",dict(so=.62,hr=(4,-6,0),sp=(4,-14,0))),(.44,"o",dict(sh=0,so=.70,P=(-.32,-.36,1.24),d=n_(-.45,-.35,.75),e=n_(-.5,-.8,-.2),sp=(2,-22,0))),(.66,"io",dict(GUARDIA)))
ENVAINAR=claves(GUARDIA,(.22,"io",dict(P=(-.20,-.46,1.16),d=n_(.55,.25,.55),e=n_(-.4,-.6,.7),gL=0,cL=.8,FL=((.24,-.13,1.10),n_(-.35,-.7,-.4),n_(-.6,-.1,-.6)))),(.44,"io",dict(sh=1,so=.66,hr=(5,14,0),sp=(6,10,0))),(.72,"io",dict(so=0,hip=(0,0,-.03))),(1.0,"io",dict(CALMA)))
# 1: tajo diagonal de su hombro derecho a la cadera izquierda, con paso
C1=claves(GUARDIA,(.13,"o",dict(P=(-.20,-.10,1.47),d=n_(-.30,.62,.68),e=n_(-.1,-.70,.62),hip=(-.03,.05,-.07),hr=(-2,-34,0),sp=(-4,-22,-4),hd=(2,40,0),fR=(-.10,-.22,.05,0,12),eR=(-.9,.2,.1),eL=(.5,-.3,-.2))),
 (.185,"i2",dict(P=(-.06,-.46,1.33),d=n_(-.12,-.72,.62),e=n_(.35,-.55,-.70),hr=(10,-6,0),sp=(8,2,0),hd=(-6,6,0),hip=(0,-.16,-.12),fR=(-.09,-.46,.04,2,-10))),(.225,"l",dict(P=(.08,-.50,1.08),d=n_(.25,-.93,-.10),e=n_(.50,.05,-.86),hr=(15,14,0),sp=(12,16,3),hd=(-12,-16,0),hip=(.01,-.22,-.17),fR=(-.09,-.50,0,2,0))),
 (.30,"o",dict(P=(.24,-.30,.86),d=n_(.62,-.45,-.62),e=n_(.45,.45,-.62),hr=(17,26,0),sp=(14,24,4),hd=(-14,-34,0),hip=(.02,-.24,-.19),fL=(.13,.22,0,-34,34))),(.42,"o",dict(P=(.26,-.24,.84),d=n_(.72,-.30,-.60))),(.66,"io",dict(GUARDIA,hip=(0,.03,-.085))))
# 2: revés horizontal, sale de donde acaba el 1
f1=C1[-3][2]
C2=claves(con(f1),(.10,"o",dict(P=(.25,-.12,1.10),d=n_(.72,.62,.18),e=n_(.55,-.8,0),hr=(8,34,0),sp=(6,30,0),hd=(-4,-50,0),hip=(.03,-.18,-.15),eL=(.6,.5,-.3),eR=(-.1,-.5,-.6))),
 (.155,"i2",dict(P=(.12,-.46,1.17),d=n_(.62,-.78,.06),e=n_(-.75,-.6,0),hr=(9,12,0),sp=(7,6,0),hd=(-5,-12,0),hip=(0,-.26,-.17),fL=(.14,-.20,.06,-10,10))),(.195,"l",dict(P=(-.10,-.52,1.18),d=n_(-.35,-.93,.03),e=n_(-.93,.35,0),hr=(9,-14,0),sp=(7,-14,0),hd=(-5,20,0),fL=(.13,-.44,.03,-4,-8))),
 (.27,"o",dict(P=(-.40,-.30,1.16),d=n_(-.92,.28,.10),e=n_(-.28,-.95,.05),hr=(8,-34,0),sp=(6,-32,-3),hd=(-4,56,0),hip=(-.02,-.30,-.19),fL=(.13,-.47,0,-4,0),fR=(-.15,.12,0,-30,26),gL=0,cL=.15,abL=5,FL=((.40,-.05,1.02),n_(.75,-.1,-.45),n_(-.2,-.6,-.7)),eL=(.4,.8,-.4))),(.40,"o",dict(P=(-.42,-.24,1.14),d=n_(-.86,.44,.08))),(.68,"io",dict(GUARDIA)))
# 3: remate girando en el aire, con el viento detrás
f2_=C2[-3][2]
C3=claves(con(f2_),(.17,"io",dict(hip=(0,-.24,-.27),hr=(16,-46,0),sp=(14,-34,0),hd=(-8,60,0),P=(-.42,.02,1.02),d=n_(-.62,.74,-.12),e=n_(-.7,-.6,-.2),FL=((.30,-.28,1.16),n_(-.6,-.7,.1),n_(-.6,.3,-.6)),fL=(.14,-.34,0,-8,18),fR=(-.15,.14,0,-26,20))),
 (.27,"i2",dict(ry=70,hip=(0,-.30,.10),hr=(10,-30,-8),sp=(8,-24,0),hd=(-4,44,0),fL=(.12,-.02,.16,0,38),fR=(-.12,.06,.22,0,40),P=(-.46,-.10,1.12),d=n_(-.93,.30,.05),e=n_(-.3,-.95,0),FL=((.40,.04,1.12),n_(.8,.2,-.2),n_(0,-.4,-.9)))),(.36,"l",dict(ry=215,hip=(0,-.36,.20),hr=(8,-6,-6),P=(-.44,-.26,1.16),d=n_(-.88,-.45,.05),e=n_(.45,-.88,0))),
 (.45,"l",dict(ry=352,hip=(0,-.42,-.06),hr=(14,14,0),sp=(12,16,0),hd=(-10,-14,0),P=(-.20,-.50,1.12),d=n_(-.30,-.95,-.06),e=n_(.95,-.30,-.1),fL=(.19,-.52,.03,-4,-10),fR=(-.20,.34,.05,-40,22))),(.53,"o",dict(ry=360,hip=(.02,-.40,-.31),hr=(20,34,0),sp=(16,32,4),hd=(-18,-48,0),P=(.36,-.40,.92),d=n_(.86,-.42,-.20),e=n_(.42,.88,-.2),fL=(.20,-.55,0,-4,0),fR=(-.22,.36,0,-46,30),gL=0,FL=((.30,.24,1.10),n_(.3,.85,-.1),n_(-.4,.2,-.9)),kn=.2)),
 (.74,"o",dict(P=(.38,-.36,.90),d=n_(.90,-.30,-.24),hip=(.02,-.40,-.32))),(1.08,"io",dict(GUARDIA,ry=360)))
AEREO=claves(caer(0),(.12,"o",dict(gL=1,cL=1,P=(-.06,-.02,1.62),d=n_(-.05,.75,.62),e=n_(0,-.62,.75),hr=(-14,0,0),sp=(-16,0,0),hd=(16,0,0),eR=(-.9,-.1,.2),eL=(.9,-.1,.2),fL=(.13,.28,.34,0,60),fR=(-.12,.16,.40,0,60))),(.19,"i2",dict(P=(0,-.52,1.22),d=n_(0,-.95,.05),e=n_(0,-.05,-1),hr=(24,0,0),sp=(22,0,0),hd=(-14,0,0),fL=(.13,.05,.26,0,30),fR=(-.12,-.18,.30,0,20))),(.26,"o",dict(P=(.02,-.40,.86),d=n_(.05,-.62,-.78),e=n_(0,.75,-.62),hr=(32,0,0),sp=(26,0,0),hd=(-26,0,0))),(.55,"io",caer(0)))
ESQUIVA=claves(GUARDIA,(.07,"o",dict(cf=0,hip=(0,-.06,-.30),hr=(34,-10,0),sp=(18,-14,0),hd=(-34,14,0),fL=(.12,.42,0,-10,46),fR=(-.10,-.22,0,2,0),gL=0,cL=.2,abL=4,P=(-.34,.24,.98),d=n_(-.22,.92,-.02),e=n_(-.1,0,-1),FL=((.36,.22,.98),n_(.35,.85,-.2),n_(-.2,.3,-.9)),eL=(.5,.2,.6),eR=(-.6,.1,.6))),(.16,"o",dict(hip=(0,-.12,-.36),hr=(44,-16,0),sp=(16,-10,0),hd=(-42,18,0),fL=(.10,.66,.10,-6,66),fR=(-.10,-.38,.05,2,4))),(.27,"io",dict(hip=(0,-.06,-.30),fR=(-.10,-.44,0,2,-6),fL=(.12,.34,.12,-8,40))),(.42,"io",dict(GUARDIA)))
ESQUIVA_ATRAS=claves(GUARDIA,(.07,"o",dict(hip=(0,.10,-.22),hr=(18,-20,0),sp=(12,0,0),hd=(-12,14,0),fL=(.14,.30,0,-20,30),fR=(-.11,-.22,.03,2,-14))),(.20,"o",dict(hip=(0,.10,-.02),hr=(20,-22,0),sp=(14,-6,0),fL=(.14,.34,.14,-20,42),fR=(-.12,-.30,.18,4,30),gL=0,cL=.1,abL=6,P=(-.36,.02,1.14),d=n_(-.40,.70,.42),e=n_(-.6,-.6,.4),FL=((.24,-.46,1.16),n_(.1,-.75,.5),n_(-.1,-.7,-.6)))),(.32,"io",dict(hip=(0,.04,-.24),fL=(.15,.30,0,-24,16),fR=(-.13,-.30,0,4,0))),(.50,"io",dict(GUARDIA)))
SALTO=claves(GUARDIA,(.09,"o",dict(hip=(0,.02,-.30),hr=(24,-8,0),sp=(16,0,0),hd=(-20,4,0),gL=0,cL=.1,abL=5,P=(-.34,.14,.86),d=n_(-.3,.85,-.2),e=n_(-.2,-.2,-.95),FL=((.34,.14,.80),n_(.2,.35,-.9),n_(-.3,.8,.3)))),(.20,"o",dict(hip=(0,-.02,.05),hr=(4,-8,0),sp=(-6,0,0),hd=(-10,4,0),P=(-.42,-.05,1.36),d=n_(-.4,.5,.7),FL=((.38,-.16,1.60),n_(.3,-.2,.9),n_(.1,-.6,-.7)),fL=(.13,.26,.12,-6,64),fR=(-.12,-.10,.36,4,34))),(.45,"io",caer(0)))
ATERRIZA=claves(caer(0),(.07,"o",dict(GUARDIA,hip=(0,.0,-.30),hr=(22,-14,0),sp=(16,6,0),hd=(-18,6,0),P=(-.20,-.26,.86),d=n_(-.1,-.86,.25),gL=0,cL=.2,FL=((.30,-.22,.70),n_(.2,-.5,-.8),n_(-.4,.3,-.7)))),(.30,"io",dict(GUARDIA)))
# Q: del costado bajo hacia arriba, a una mano, lanzando la media luna
VIENTO=claves(GUARDIA,(.17,"o",dict(hip=(-.02,.10,-.24),hr=(14,-52,0),sp=(14,-30,0),hd=(-8,74,0),P=(-.40,.24,.88),d=n_(-.42,.80,-.42),e=n_(-.35,-.55,-.75),gL=0,cL=.08,abL=6,FL=((.12,-.52,1.20),n_(-.1,-.7,.65),n_(-.2,-.75,-.6)),fL=(.18,-.10,0,-14,4),fR=(-.18,.30,0,-58,14),kn=.15)),(.34,"io",dict(hip=(-.03,.13,-.29),P=(-.42,.30,.84),d=n_(-.36,.84,-.42))),
 (.405,"i2",dict(hip=(.02,-.06,-.20),hr=(6,-8,0),sp=(4,0,0),hd=(-4,8,0),P=(-.24,-.44,.98),d=n_(-.42,-.86,-.10),e=n_(.35,-.25,.90),fR=(-.12,-.20,.06,-12,-6),FL=((.36,-.10,1.04),n_(.6,.1,-.6),n_(-.2,.5,-.8)))),(.445,"l",dict(hip=(.03,-.18,-.12),hr=(-2,20,0),sp=(-4,20,0),hd=(0,-22,0),P=(.08,-.50,1.36),d=n_(.28,-.70,.66),e=n_(.65,.45,.60),fR=(-.11,-.42,.02,0,-6))),(.54,"oo",dict(hip=(.04,-.20,-.09),hr=(-6,34,0),sp=(-10,36,-6),hd=(4,-56,0),P=(.30,-.22,1.62),d=n_(.62,.28,.74),e=n_(.35,.80,-.5),fR=(-.11,-.45,0,2,0),fL=(.16,.12,0,-40,36),FL=((.44,.24,1.00),n_(.5,.8,-.3),n_(-.2,.1,-1)))),(.74,"o",dict(P=(.31,-.18,1.62),d=n_(.62,.36,.70))),(1.02,"io",dict(GUARDIA)))
# E: recoge el aire del suelo con la palma y lo levanta
ASCENSO=claves(GUARDIA,(.20,"o",dict(hip=(0,.02,-.42),hr=(34,-14,0),sp=(24,-12,0),hd=(-22,16,0),gL=0,cL=.10,abL=8,P=(-.38,.26,.86),d=n_(-.32,.90,.10),e=n_(-.2,0,-.95),FL=((.20,-.42,.42),n_(.0,-.92,-.15),n_(0,-.1,1)),fL=(.20,.16,0,-20,24),fR=(-.18,-.22,0,8,0),kn=.35,eL=(.8,.2,.1))),(.34,"io",dict(hip=(0,0,-.46),FL=((.08,-.46,.36),n_(-.2,-.92,-.10),n_(0,-.1,1)))),(.46,"i2",dict(hip=(0,-.02,-.02),hr=(0,0,0),sp=(-6,10,0),hd=(-14,-4,0),FL=((.16,-.40,1.40),n_(.05,-.45,.85),n_(0,-.5,.8)),P=(-.42,.06,1.00),fL=(.13,.16,.0,-8,58),fR=(-.12,-.06,.10,4,46),kn=0,eL=(.6,-.4,-.4))),(.60,"oo",dict(hip=(0,-.02,.10),hr=(-8,6,0),sp=(-14,14,0),hd=(-20,-6,0),FL=((.20,-.16,1.86),n_(.10,.10,1),n_(-.1,-.75,.4)),P=(-.46,-.02,1.16),d=n_(-.6,.55,-.35),fL=(.12,.20,.16,-4,68),fR=(-.10,-.06,.34,4,50))),(.95,"io",caer(0)))
# R: envaina, comprime el aire en la vaina y desenvaina de golpe
IAI=con(CALMA,sh=1,so=0,gR=1,cR=1,cL=.9,FL=((.215,-.165,1.085),n_(-.30,-.55,-.50),n_(-.70,0,-.45)),eL=(.8,.6,-.2),eR=(-.5,-.2,-.7),hip=(0,.06,-.34),hr=(26,40,0),sp=(16,16,0),hd=(-26,-50,0),fL=(.18,.42,0,-34,26),fR=(-.12,-.34,0,2,0),kn=.12)
DESENVAINE=claves(GUARDIA,(.12,"io",dict(P=(-.18,-.50,1.14),d=n_(.62,.20,.50),e=n_(-.4,-.6,.7),gL=0,cL=.8,FL=IAI["FL"])),(.24,"io",dict(sh=1,so=.62,hr=(10,22,0),sp=(8,12,0))),(.36,"i2",dict(IAI)),(.80,"io",dict(hip=(0,.10,-.40),hr=(30,48,0),sp=(18,20,0),hd=(-30,-60,0))),
 (.845,"i2",dict(so=.40,hr=(24,20,0),sp=(12,4,0),hd=(-22,-20,0),hip=(0,-.10,-.36),fR=(-.10,-.56,.03,2,-8))),(.88,"l",dict(sh=0,so=.66,P=(.02,-.54,1.12),d=n_(.55,-.82,.08),e=n_(-.8,-.55,0),hr=(20,-6,0),sp=(8,-12,0),hd=(-16,12,0),hip=(0,-.24,-.36),fR=(-.10,-.66,0,2,0))),(.91,"l",dict(P=(-.30,-.50,1.18),d=n_(-.60,-.80,.06),e=n_(-.8,.6,0),hr=(16,-22,0),sp=(4,-24,0),hd=(-10,38,0))),(.99,"oo",dict(P=(-.56,-.10,1.24),d=n_(-.88,.42,.20),e=n_(-.4,-.9,0),hr=(14,-34,0),sp=(0,-36,-4),hd=(-8,62,0),hip=(-.02,-.30,-.38),fL=(.16,.62,0,-40,48),fR=(-.12,-.66,0,2,0),FL=((.30,-.02,.98),n_(.2,-.2,-.9),n_(-.6,.4,-.4)))),(1.42,"o",dict(P=(-.57,-.06,1.25),d=n_(-.86,.46,.22),hip=(-.02,-.30,-.39))),(1.80,"io",dict(GUARDIA)))
DESVIO=claves(BLOQ,(.06,"o",dict(hip=(0,.10,-.20),hr=(2,-44,0),sp=(2,-14,0),FL=((-.02,-.38,1.30),n_(-.45,-.3,.8),n_(-.2,-.95,0)))),(.15,"oo",dict(hip=(.02,-.06,-.16),hr=(8,-4,0),sp=(8,14,0),hd=(-6,-4,0),FL=((.40,-.48,1.28),n_(.50,-.45,.6),n_(.55,-.75,-.1)),P=(-.36,.10,1.30),fL=(.17,-.40,0,-2,0))),(.32,"o",dict(FL=((.42,-.44,1.26),n_(.55,-.45,.55),n_(.55,-.75,-.1)))),(.52,"io",dict(BLOQ)))
DANO=claves(GUARDIA,(.06,"o",dict(hip=(.02,.16,-.12),hr=(-16,10,8),sp=(-14,16,6),hd=(6,-20,-8),gL=0,cL=.2,P=(-.36,-.12,1.06),d=n_(-.6,-.3,.6),FL=((.40,-.22,1.10),n_(.6,-.5,.1),n_(-.3,-.4,-.8)),fR=(-.13,-.10,.03,6,-16),fL=(.16,.40,0,-30,10))),(.22,"o",dict(hip=(.02,.20,-.20),hr=(10,4,4),sp=(14,6,2),hd=(-4,-4,0))),(.48,"io",dict(GUARDIA)))
BLOQ_IN=claves(GUARDIA,(.14,"oo",dict(BLOQ)))
CLIPS=[("reposo",reposo,3.6),("correr",correr,.60),("guardia",guardia,2.6),("correr_arma",lambda u:correr(u,True),.58),("caer",caer,.9),("bloquear",bloquear,1.0),("sacar",SACAR,0),("envainar",ENVAINAR,0),("combo1",C1,0),("combo2",C2,0),("combo3",C3,0),("aereo",AEREO,0),("esquiva",ESQUIVA,0),("esquiva_atras",ESQUIVA_ATRAS,0),("salto",SALTO,0),("aterriza",ATERRIZA,0),("corte_viento",VIENTO,0),("ascenso",ASCENSO,0),("desenvaine",DESENVAINE,0),("desvio",DESVIO,0),("bloquea",BLOQ_IN,0),("dano",DANO,0)]
def en(nombre,t):
    n,f,T=next(c for c in CLIPS if c[0]==nombre); return f(t/T) if T else muestra(f,t)
def tira(nombre,poses,az=55,el=6,dist=5.4,w=430,h=560,cols=8,z=.95):
    r=Rig(); ob=r.o; ob.animation_data_create(); ac=ob.animation_data.action; ob.animation_data.action=None; out=[]
    for i,(c,t,*a) in enumerate(poses):
        r.aplica(r.pose(en(c,t)),{}); bpy.context.view_layer.update(); p=vk.shot("_a%d"%i,az=a[0] if a else az,el=el,dist=dist,target=(0,-.12,z),lens=70,w=w,h=h,samples=8); im=bpy.data.images.load(p,check_existing=False); x=np.empty(w*h*4,dtype="f"); im.pixels.foreach_get(x); out.append(x.reshape(h,w,4)); bpy.data.images.remove(im); os.remove(p)
    while len(out)%cols: out.append(out[-1]*0+.6)
    a=np.concatenate([np.concatenate(out[i:i+cols],1) for i in range(0,len(out),cols)][::-1],0); im=bpy.data.images.new("_s",a.shape[1],a.shape[0]); im.pixels.foreach_set(a.ravel()); im.filepath_raw=os.path.join(vk.ROOT,"capturas",nombre+".png"); im.file_format="PNG"; im.save(); bpy.data.images.remove(im); ob.animation_data.action=ac

def hornea():
    r=Rig(); ob=r.o; ob.animation_data_create(); bpy.context.scene.render.fps=FPS
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    for n,f,T in CLIPS:
        ac=bpy.data.actions.new(n); ac.use_fake_user=True; ob.animation_data.action=ac; D=T or f[-1][0]; N=round(D*FPS); prev={}
        for i in range(N+1):
            t=D*i/N; r.aplica(r.pose(f(t/T) if T else muestra(f,t)),prev)
            for b in r.usa:
                pb=ob.pose.bones[b]; pb.keyframe_insert("rotation_quaternion",frame=i)
                if b in("hips","arma"): pb.keyframe_insert("location",frame=i)
    return len(bpy.data.actions)
def exporta():
    ob=bpy.data.objects["ESQUELETO"]; j=bpy.data.objects["PROTA"]; c=bpy.data.collections["Export"]; c.hide_viewport=False; c.hide_render=False
    for x in bpy.context.view_layer.objects: x.select_set(False)
    for x in(j,ob): x.hide_set(False); x.select_set(True)
    bpy.context.view_layer.objects.active=j; w=bpy.context.window_manager.windows[0]; ar=next(a for a in w.screen.areas if a.type=="VIEW_3D"); f=vk.ROOT+"/export/protagonista.glb"
    with bpy.context.temp_override(window=w,area=ar,region=next(r for r in ar.regions if r.type=="WINDOW")):
        bpy.ops.export_scene.gltf(filepath=f,use_selection=True,export_format="GLB",export_image_format="JPEG",export_image_quality=90,export_vertex_color="ACTIVE",export_animations=True,export_animation_mode="ACTIONS",export_force_sampling=True,export_optimize_animation_size=True,export_skins=True,export_def_bones=False,export_yup=True)
    c.hide_viewport=True; c.hide_render=True; return os.path.getsize(f)//1024
