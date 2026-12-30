
from piezas import *
CREMA=(0.95,0.91,0.80); OSC=(0.34,0.23,0.16); TUN=(0.93,0.83,0.55); PAJA=(0.82,0.68,0.42); VENDA=(0.86,0.78,0.62); MARR=(0.66,0.49,0.33)
def nz(a,s,seed): return np.array([noise.noise(Vector((float(q[0])*s+seed,float(q[1])*s,float(q[2])*s*0.6))) for q in a])
def smooth_edge(o,sel,n=20):
    me=o.data; e=edges(me); l=np.empty(len(me.loops),dtype=np.int32); me.loops.foreach_get("edge_index",l); c=np.bincount(l,minlength=len(e)); be=e[c==1]; b=np.zeros(len(me.vertices),bool); b[be.ravel()]=True; a=cos(me)
    setcos(me,smooth(a,be,n,b&sel(a)))
def center(pts,lo,hi,n,rad):
    """eje real del miembro medido en el cuerpo"""
    a=cos(bpy.data.objects["COL_cuerpo"].data); a=a[a[:,0]>0.03]; o=[]
    for i in range(n):
        t=lo+(hi-lo)*i/(n-1); c=np.array(limb(pts,t)); x=np.array((limb(pts,min(t+.05,2))-limb(pts,max(t-.05,0))).normalized())
        for _ in range(4):
            d=a-c; m=(np.abs(d@x)<0.012)&(np.linalg.norm(d,axis=1)<rad); q=a[m]; c=c+((q.max(0)+q.min(0))/2-c)*0.9 if len(q)>5 else c; 
        o.append(tuple(c))
    return o
def push(o,tree,off):
    a=cos(o.data)
    for i,p in enumerate(a):
        q,n,_,_=tree.find_nearest(Vector(p)); s=(Vector(p)-q).dot(n)
        if s<off: a[i]=q+n*off
    setcos(o.data,a)
def tunica():
    def keep(a):
        p=a.copy(); p[:,0]=abs(p[:,0]); ab,ac,at=near(p,ARM); z=a[:,2]; arm=(p[:,0]>0.19)&(ab<0.12); neck=np.hypot(a[:,0],a[:,1])<0.072; V=(a[:,1]<-0.03)&(p[:,0]<0.082*(z-1.13)/0.32)&(z>1.13)
        return (z>1.05)&(z<1.50)&~(arm&(at>1.28))&~((z>1.44)&neck)&~V&~((p[:,0]>0.22)&(z<1.0))
    o=region("TUNICA",2,keep); me=o.data; smooth_edge(o,lambda a:a[:,2]>1.1,40); a=cos(me); e=edges(me); b=boundary(me); a=smooth(a,e,60,~b); setcos(me,a); nr=np.empty(len(a)*3); me.vertices.foreach_get("normal",nr); nr=nr.reshape(-1,3)
    sg=np.where(a[:,0]<0,-1.0,1.0); p=a.copy(); p[:,0]=abs(p[:,0]); ab,ac,at=near(p,ARM); w=ss(0.17,0.25,p[:,0]); d=p-ac; rr=np.linalg.norm(d,axis=1)+1e-6
    goal=(0.068+0.050*np.clip(at/1.28,0,1))*(1+0.12*nz(a,8,9)); new=ac+d/rr[:,None]*np.maximum(goal,rr)[:,None]; new[:,2]-=ss(0.3,1.2,at)*np.clip(-(d[:,2])/rr,0,1)*0.06
    n2=nr.copy(); n2[:,0]*=sg; p=(p+n2*0.014)*(1-w)[:,None]+new*w[:,None]; a=p; a[:,0]*=sg; setcos(me,a); nb=b&(a[:,2]>1.12)&(np.abs(a[:,0])<0.17)
    sim(o,np.maximum(ss(1.115,1.08,a[:,2])*(np.abs(a[:,0])<0.2),nb*1.0),frames=38,shrink=-0.05,bend=0.25,quality=6); setcos(me,smooth(cos(me),e,1,~b)); mat(o,"tunica",TUN)
def camisa():
    def keep(a):
        z=a[:,2]; x=np.abs(a[:,0]); return (z>1.08)&(z<1.47)&(x<0.12)&(a[:,1]<-0.02)&~((x<0.075*(z-1.25)/0.21)&(z>1.25))
    o=region("CAMISA",1,keep); smooth_edge(o,lambda a:a[:,2]>1.0,15); me=o.data; b=boundary(me); a=smooth(cos(me),edges(me),14,~b); setcos(me,a); nr=np.empty(len(a)*3); me.vertices.foreach_get("normal",nr); setcos(me,a+nr.reshape(-1,3)*0.006); mat(o,"crema",CREMA)
def cuello(name,tree,P,w,off,side,th=0.0045):
    path=catmull([(p[0]*side,p[1],p[2]) for p in P],90); A=[];nor=[]
    for p in path:
        q,n,_,_=tree.find_nearest(p); r=Vector((p.x,p.y+0.02,0.25 if p.z>1.44 else 0)).normalized(); 
        if n.dot(r)<0: n=-n
        A.append(tuple(q+n*off if (q-p).length<0.04 else p)); nor.append((n*0.7+r*0.5).normalized())
    A=np.array(A)
    N=np.array([tuple(n) for n in nor])
    for _ in range(14): A[1:-1]=A[1:-1]*0.5+(A[:-2]+A[2:])*0.25; N[1:-1]=N[1:-1]*0.5+(N[:-2]+N[2:])*0.25
    prof=[(-1,-0.6),(-1,0.5),(-0.9,1.0),(-0.5,0.95),(0,1.0),(0.5,0.95),(0.9,1.0),(1,0.5),(1,-0.6),(0,-0.6)]
    o=ribbon(name,[Vector(p) for p in A],[Vector(n) for n in N],w,th,prof=prof); 
    v=cos(o.data); k=len(prof)
    for i,p in enumerate(v):
        q,n,_,_=tree.find_nearest(Vector(p)); s=(Vector(p)-q).dot(n); h=off*0.6+max(prof[i%k][1],-0.2)*th
        if s<h and abs(s)<0.03: v[i]=q+n*h
    w3=v.reshape(-1,k,3)
    for _ in range(18): w3[1:-1]=w3[1:-1]*0.4+(w3[:-2]+w3[2:])*0.3
    setcos(o.data,w3.reshape(-1,3)); return o
def cuellos():
    t=bvh("TUNICA"); base=[(0,0.060,1.485),(0.050,0.050,1.490),(0.080,0.010,1.482),(0.082,-0.035,1.445),(0.066,-0.085,1.375)]
    a=cuello("c1~",t,base+[(0.036,-0.125,1.25),(0.004,-0.13,1.12)],0.046,0.003,-1); b=cuello("c2~",t,base+[(0.036,-0.125,1.25),(-0.022,-0.13,1.10)],0.046,0.008,1); mat(join("CUELLO",[a,b]),"marron",MARR)
    t=bvh("CAMISA","COL_cuerpo"); base=[(0,0.050,1.500),(0.045,0.042,1.503),(0.069,0.008,1.492),(0.070,-0.035,1.452),(0.055,-0.085,1.385)]
    a=cuello("c3~",t,base+[(0.030,-0.12,1.31),(0.002,-0.13,1.22)],0.026,0.002,-1,0.003); b=cuello("c4~",t,base+[(0.030,-0.12,1.31),(-0.012,-0.13,1.21)],0.026,0.005,1,0.003); mat(join("CUELLO_INT",[a,b]),"crema",CREMA)
def fajin():
    t=bvh("FALDON","PANTALON"); t2=bvh("TUNICA"); obs=[]
    for b,(zc,h,tilt,ph,off) in enumerate([(1.072,0.050,0.010,0.4,0.004),(1.130,0.050,-0.009,1.9,0.004),(1.101,0.052,0.016,3.1,0.010)]):
        N=140; raw=[]
        for i in range(N):
            th=2*math.pi*i/N; z=zc+tilt*math.sin(th+ph); d=Vector((math.sin(th),math.cos(th),0)); raw.append(max([out(t,(0,-0.03,min(z+dz,1.09)),d,0.21,0.12) for dz in(-0.03,-.01)]+[out(t2,(0,-0.03,z+dz),d,0.176,0.12) for dz in(0,0.02)]))
        r=np.array(raw)
        for _ in range(16): r=r*0.4+(np.roll(r,1)+np.roll(r,-1))*0.3
        rows=[]
        for q in range(13):
            u=q/12-0.5; row=[]
            for i in range(N):
                th=2*math.pi*i/N; z=zc+tilt*math.sin(th+ph)+u*h*(1+0.14*math.sin(th*3+b)); fold=0.0028*math.sin(u*24+1.8*math.sin(th*2+b*2)+th)
                row.append(Vector((math.sin(th),math.cos(th),0))*(r[i]+off+0.008*(1-(2*u)**4)+fold)+Vector((0,-0.03,z)))
            rows.append(row)
        ins=lambda row:[p+(Vector((0,-0.03,p.z))-p)*0.08 for p in row]
        obs.append(grid("f%d~"%b,[ins(rows[0])]+rows+[ins(rows[-1])],closeu=True))
    mat(join("FAJIN",obs),"oscuro",OSC)
def vendas():
    t=bvh("COL_cuerpo"); L=center(LEG,1.1,1.98,14,0.10); A=center(ARM,1.05,1.97,12,0.075)
    mat(join("VENDAS_PIERNA",[wrap("v%d~"%s,t,L,0.3,len(L)-1.05,8.5,0.056,s,seed=s*1.0) for s in(1,-1)]),"venda",VENDA)
    mat(join("VENDAS_BRAZO",[wrap("b%d~"%s,t,A,len(A)-1.05,3.2 if s>0 else 0.8,7 if s>0 else 9,0.042,s,seed=2+s,th=0.0018,per=36) for s in(1,-1)]),"venda",VENDA)
def sandalias():
    a=cos(bpy.data.objects["COL_cuerpo"].data); obs=[];cor=[]
    f=a[(a[:,0]>0.05)&(a[:,2]<0.10)&(np.abs(a[:,1])<0.2)]; xy=f[:,:2]; c=xy.mean(0); ev,E=np.linalg.eigh(np.cov((xy-c).T)); U=E[:,1]; U=U*(-1 if U[1]>0 else 1); V=np.array([-U[1],U[0]]); u=(xy-c)@U; v=(xy-c)@V; u0,u1=u.min(),u.max(); L=u1-u0
    t=bvh("COL_cuerpo"); low=f[:,2]<0.045
    def halfw(k,s):
        m=low&(np.abs((u-u0)/L-k)<0.06); q=v[m]; return (q.max() if s>0 else q.min()) if len(q) else 0
    for sx in(1,-1):
        P=lambda uu,vv,z:Vector(((c[0]+U[0]*uu+V[0]*vv)*sx,c[1]+U[1]*uu+V[1]*vv,z))
        ring=[];n=64
        ks=[0.02+0.96*(0.5-0.5*math.cos(math.pi*i/(n//2))) for i in range(n//2+1)]
        up=[(k,halfw(k,1)+0.007) for k in ks]; dn=[(k,halfw(k,-1)-0.007) for k in ks][::-1]; mid=lambda k:(halfw(k,1)+halfw(k,-1))/2
        pts=[]
        for lst in(up,dn):
            for k,w in lst:
                e=min(1,((k-0.0)/0.10)**.5 if k<0.10 else 1,((1.0-k)/0.10)**.5 if k>0.90 else 1); pts.append((u0-0.006+(L+0.014)*k,mid(k)+(w-mid(k))*e))
        Q=np.array(pts); Qe=np.array([[i,(i+1)%len(Q)] for i in range(len(Q))]); Q=smooth(np.c_[Q,np.zeros(len(Q))],Qe,4)[:,:2]
        M=22; rows=[]
        top=[]; 
        # trenzado de paja en la suela: cuerdas transversales
        h=len(Q)//2
        for i in range(1,h-1):
            pass
        def width(uu):
            s=[]
            for i in range(len(Q)):
                a0,b0=Q[i],Q[(i+1)%len(Q)]
                if (a0[0]-uu)*(b0[0]-uu)<=0 and a0[0]!=b0[0]: s.append(a0[1]+(b0[1]-a0[1])*(uu-a0[0])/(b0[0]-a0[0]))
            return (min(s),max(s)) if len(s)>1 else (0,0)
        nr=30
        for i in range(nr):
            uu=Q[:,0].min()+0.004+(Q[:,0].max()-Q[:,0].min()-0.008)*(i+0.5)/nr; w0,w1=width(uu); m=max(4,int((w1-w0)/0.007)); row=[P(uu,w0+(w1-w0)*j/m,-0.011+0.0016*math.sin(j*math.pi+i*math.pi)) for j in range(m+1)]; obs.append(rope("s%d_%d~"%(sx,i),row,0.0062,2.5,2,sides=5))
        obs.append(rope("sb%d~"%sx,[P(q[0],q[1],-0.010) for q in Q],0.0075,26,3,closed=True,sides=6))
        def F(k,ang,up=0.003):
            uu=u0+L*k; hz=0.030+0.045*ss(0.55,0.2,k); o=P(uu,mid(min(k,.95)),hz*0.8); d=(P(uu,mid(min(k,.95))+math.cos(ang)*0.1,hz*0.8+math.sin(ang)*0.1)-o).normalized(); r=out(t,o,d,0.09,0.03); return o+d*(r+up)
        big=0.018
        for s in(1,-1):
            q=[P(u0+L*0.80,mid(.8)-0.010,-0.004),F(0.74,R(100),0.004),F(0.62,R(90-s*8),0.004),F(0.48,R(90-s*38),0.004),F(0.36,R(90-s*75),0.004),P(u0+L*0.27,(halfw(.27,1) if s>0 else halfw(.27,-1)),0.0)]
            cor.append(rope("co%d%d~"%(sx,s),catmull(q,40),0.0042,14,2,sides=6))
        LG=center(LEG,1.86,1.98,3,0.08)
        for j,(lt,off) in enumerate([(0.3,0.007),(1.1,0.007)]):
            cc=limb(LG,lt); pth=[]
            for i in range(44):
                aa=2*math.pi*i/44; d=Vector((math.sin(aa),math.cos(aa),0.10*math.sin(aa+j*2))).normalized(); r=out(t,cc,d,0.09,0.04); pth.append(Vector(((cc.x+d.x*(r+off))*sx,cc.y+d.y*(r+off),cc.z+d.z*(r+off))))
            cor.append(rope("ca%d%d~"%(sx,j),pth,0.0042,20,2,closed=True,sides=6))
    mat(join("SANDALIAS",obs),"paja",PAJA); mat(join("CORDONES",cor),"cuerda",(0.55,0.40,0.26))
def sombrero():
    NU,NV=288,46; Rm=0.285; H=0.165; rows=[]; low=[]
    prof=lambda k:H*(1-k)**1.0*(1+0.16*k)-0.0
    for j in range(NV):
        k=j/(NV-1); r=Rm*max(k,0.012); z=prof(k)-0.012*ss(0.86,1,k); row=[];rl=[]
        for i in range(NU):
            th=2*math.pi*i/NU; amp=0.0022*ss(0.05,0.2,k); wv=math.cos(i*math.pi/3+(j//2%2)*math.pi)*amp+0.0009*math.cos(j*math.pi); dent=0.007*k*k*noise.noise(Vector((math.cos(th)*1.3,math.sin(th)*1.3,2)))
            row.append(Vector((r*math.sin(th),r*math.cos(th),z+wv+dent))); rl.append(Vector((r*math.sin(th)*0.99,r*math.cos(th)*0.99,z-0.007-wv*0.5+dent)))
        rows.append(row); low.append(rl)
    obs=[grid("h1~",rows,closeu=True),grid("h2~",[r[::-1] for r in low],closeu=True)]
    ringp=lambda k,dz:[Vector((Rm*k*math.sin(2*math.pi*i/160),Rm*k*math.cos(2*math.pi*i/160),prof(k)-0.012*ss(0.86,1,k)+dz+0.007*k*k*noise.noise(Vector((math.cos(2*math.pi*i/160)*1.3,math.sin(2*math.pi*i/160)*1.3,2))))) for i in range(160)]
    obs.append(rope("h3~",ringp(1.0,-0.003),0.0072,46,3,closed=True,sides=6))
    for k in(0.94,0.70,0.45): obs.append(rope("h4%d~"%int(k*100),ringp(k,0.0035),0.0030,60,2,closed=True,sides=5))
    rng=np.random.default_rng(4)
    for i in range(70): # pajas sueltas en el borde
        th=rng.uniform(0,2*math.pi); L=rng.uniform(0.012,0.042); s=rng.uniform(-.5,.5); d=Vector((math.sin(th),math.cos(th),0)); q=Vector((d.y,-d.x,0)); b=d*Rm*0.97+Vector((0,0,-0.010)); obs.append(rope("p%d~"%i,[b,b+d*L*0.5+q*s*L*.3+Vector((0,0,-L*.12)),b+d*L+q*s*L+Vector((0,0,-L*rng.uniform(.2,.6)))],0.0014,0.5,1,sides=4))
    h=join("SOMBRERO",obs); mat(h,"paja",PAJA)
    capr=[[Vector((0.052*math.sin(a)*q*(1+0.05*math.sin(a*8)),0.052*math.cos(a)*q*(1+0.05*math.sin(a*8)),H+0.007-0.032*q**1.5)) for a in [2*math.pi*i/48 for i in range(48)]] for q in(0.02,0.3,0.55,0.8,1.0)]
    k1=grid("k1~",capr,closeu=True); k2=rope("k2~",[Vector((0.05*math.sin(2*math.pi*i/60),0.05*math.cos(2*math.pi*i/60),H-0.022)) for i in range(60)],0.004,14,2,closed=True); k=join("REMATE",[k1,k2]); mat(k,"oscuro",OSC)
    for o in(h,k): o.location=(0,-0.052,1.605); o.rotation_euler=(R(9),R(-3),0)
def foto():
    vk.sheet("05_capas",[dict(az=0),dict(az=40),dict(az=180)],dist=4.4,target=(0,0,0.9),w=760,h=1000)
    vk.sheet("05_detalle",[dict(az=15,target=(0,0,1.45),dist=2.0,el=2),dict(az=25,target=(0.1,0,0.15),dist=1.9,el=20)],w=900,h=900)
ALL=[tunica,camisa,cuellos,fajin,vendas,sandalias,sombrero,foto]
