
from boss_a import *
rg=np.random.default_rng(7)
PROF=[(-1,-.05),(-.72,.80),(-.42,.42),(-.12,1.05),(.18,.50),(.50,.92),(1,-.05),(0,-.40)]
PB=(.245,.27,.315); PT=(.46,.51,.55)
def attr(me,n,v):
    t=me.attributes.get(n) or me.attributes.new(n,"FLOAT","POINT"); t.data.foreach_set("value",np.asarray(v,dtype="f"))
def frame(P):
    n=len(P); T=[(P[min(i+1,n-1)]-P[max(i-1,0)]).normalized() for i in range(n)]; N=T[0].orthogonal().normalized(); o=[]
    for t in T: N=(N-t*N.dot(t)).normalized(); o.append((t,N.copy(),t.cross(N)))
    return o
CU_L=catmull([Vector(HF(q)) for q in[(.26,-2.84,3.10),(.62,-2.80,3.20),(1.08,-2.86,3.16),(1.46,-3.16,3.14),(1.62,-3.62,3.36),(1.52,-3.98,3.78),(1.30,-4.08,4.16)]],150)
CU_R=catmull([Vector(HF(q)) for q in[(-.26,-2.84,3.10),(-.64,-2.78,3.18),(-1.10,-2.82,3.06),(-1.44,-3.06,3.00),(-1.58,-3.34,3.10)]],100)
def rad(k,full): return (.215*(1-k)**.62+.012) if full else .215-.075*k
def cuernos():
    obs=[]
    for full,P in((True,CU_L),(False,CU_R)):
        F=frame(P); n=len(P); rows=[]; ks=[]; su=[]; m=72
        for i,p in enumerate(P):
            k=i/(n-1); t,N,B=F[i]; r=rad(k,full); kk=k if full else k*.55; ring=.020*(1-ss(.35,.75,kk))*(abs(math.sin(i*.42))**.5-.6)*float(ss(0,.05,k)); row=[]
            for j in range(m):
                a=2*math.pi*j/m; st=.006*math.sin(a*9+i*.05)+.010*noise.noise(Vector((math.cos(a)*2,math.sin(a)*2,i*.05))); q=p+(N*math.cos(a)+B*math.sin(a)*.88)*(r+ring+st*(1-k*.6))
                if not full and i>=n-3: q+=t*(.13*abs(noise.noise(Vector((a*2.1,3,i*.1))))*2-.05)*(i-n+4)/3
                row.append(q)
            rows.append(row); ks+=[kk]*m; w_=[noise.noise(Vector((math.cos(2*math.pi*j/m)*3,math.sin(2*math.pi*j/m)*3,i*.03))) for j in range(m)]; su+=[min(1,max(0,1-abs(math.sin(i*.42+w_[j]*1.6))/.24)*(1-float(ss(.45,.85,kk)))*.9+max(0,1-abs(noise.noise(Vector((math.cos(2*math.pi*j/m)*7,math.sin(2*math.pi*j/m)*7,i*.018))))/.05)*.55) for j in range(m)]
        if not full:
            t,N,B=F[-1]; c=P[-1]
            for s,dp in((.72,-.03),(.4,-.11),(.05,-.14)): rows.append([c+(q-c)*s+t*(dp+.03*noise.noise(Vector((j*.9,s*9,1)))) for j,q in enumerate(rows[n-1])]); ks+=[1.6]*m; su+=[.3*(s<.5)]*m
        else: rows.append([P[-1]+F[-1][0]*.02]*m); ks+=[1]*m; su+=[0]*m
        o=grid("cu%d~"%full,rows,closeu=True,c="Cuernos"); attr(o.data,"punta",ss(.25,1,np.array(ks))*(np.array(ks)<1.5)+(np.array(ks)>1.5)*.75); attr(o.data,"surco",su); obs.append(o)
    return len(join("CUERNOS",obs,"Cuernos").data.vertices)
def coil(name,P,i0,i1,full,r,turns,extra=.012,c="Cuernos",strands=3):
    F=frame(P); n=int(turns*26); Q=[]
    for q in range(n+1):
        u=i0+(i1-i0)*q/n; i=int(u); f=u-i; p=P[i].lerp(P[min(i+1,len(P)-1)],f); t,N,B=F[i]; a=2*math.pi*turns*q/n; Q.append(p+(N*math.cos(a)+B*math.sin(a)*.88)*(rad(u/(len(P)-1),full)+r*.8+extra))
    return rope(name,Q,r,len(Q)*.22,strands,c=c,sides=6)
def tira(name,top,L,w,seed,c="Cuernos",side=(1,0,0),n=26,m=7,sway=.10,th=0):
    """tira de tela colgante con pliegue, roída abajo"""
    S=Vector(side).normalized(); F=S.cross(Vector((0,0,1))); rows=[]
    for i in range(n):
        k=i/(n-1); c0=Vector(top)+Vector((0,0,-L*k))+S*(sway*math.sin(k*4+seed)*k)+F*(sway*.8*math.sin(k*5+seed*2)*k); W=w*(.8+.25*k)*.5; tw=.5*math.sin(k*3+seed); D=S*math.cos(tw)+F*math.sin(tw)
        rows.append([c0+D*(W*(j/(m-1)*2-1))+F*(.012*math.cos(j*1.6+k*4))+Vector((0,0,-(k**9)*L*.16*abs(noise.noise(Vector((j*1.7,seed,2))))*2)) for j in range(m)])
    return grid(name,rows,c=c)
def campana(name,p,s,c="Cuernos"):
    """campana de bronce alargada con boca lobulada y badajo"""
    p=Vector(p); pr=[(0,0),(.10,.0),(.26,-.05),(.34,-.18),(.37,-.45),(.42,-.72),(.52,-.92),(.55,-1.0),(.49,-1.0),(.38,-.75),(.32,-.45),(.28,-.2),(0,-.14)]; m=32; rows=[]
    for r,z in pr: rows.append([p+Vector((r*math.cos(2*math.pi*j/m),r*math.sin(2*math.pi*j/m),z+(.05*math.cos(8*math.pi*j/m) if z<-.9 else 0)))*s for j in range(m)])
    rows=[[p+(q-p*s) if False else p+(q-p) for q in r] for r in rows] if False else [[p+Vector((r*math.cos(2*math.pi*j/m),r*math.sin(2*math.pi*j/m),z+(.05*math.cos(8*math.pi*j/m) if z<-.9 else 0)))*s for j in range(m)] for r,z in pr]
    o=[grid(name+"a~",rows,closeu=True,c=c)]
    for z,r in((-.30,.365),(-.62,.41),(-.86,.50)): o.append(rope(name+"b%d~"%int(-z*100),[p+Vector((r*math.cos(2*math.pi*j/28),r*math.sin(2*math.pi*j/28),z))*s for j in range(28)],.022*s,.01,1,c=c,closed=True,sides=5))
    o.append(rope(name+"c~",[p+Vector((.09*math.cos(a),0,.07+.09*math.sin(a)))*s for a in [2*math.pi*j/16 for j in range(16)]],.035*s,.01,1,c=c,closed=True,sides=6))
    o.append(rope(name+"d~",[p+Vector((0,0,-.2))*s,p+Vector((.02,0,-.7))*s,p+Vector((.02,0,-1.02))*s,p+Vector((.02,0,-1.12))*s],.07*s,.1,1,c=c,sides=8)); return join(name,o,c)
def adornos():
    cu=[];te=[];be=[]
    cu+=[coil("k1~",CU_L,34,48,True,.030,4),coil("k2~",CU_L,88,96,True,.022,3),coil("k3~",CU_R,40,54,False,.030,4),coil("k4~",CU_R,80,88,False,.026,3)]
    for q,(P,i,L,w) in enumerate([(CU_L,37,1.15,.13),(CU_L,41,.80,.11),(CU_L,45,1.0,.12),(CU_L,92,.85,.09),(CU_L,94,.55,.08),(CU_R,44,1.05,.13),(CU_R,49,.75,.11),(CU_R,84,.62,.10)]): te.append(tira("t%d~"%q,P[i]-Vector((0,0,.17)),L,w,q*1.7,side=(P[i+1]-P[i-1])))
    mat(join("TIRAS_CUERNO",te,"Cuernos"),"tela_vieja",(.80,.72,.55))
    for q,(P,i,s) in enumerate([(CU_L,92,.20),(CU_R,47,.24),(CU_R,86,.17)]):
        a=P[i]-Vector((0,0,.13)); b_=a-Vector((.02,-.02,.30+.05*q)); cu.append(rope("kc%d~"%q,[a,a.lerp(b_,.5)+Vector((.015,0,0)),b_],.016,6,2,c="Cuernos")); be.append(campana("be%d"%q,b_-Vector((0,0,.03)),s))
    mat(join("CAMPANAS_CUERNO",be,"Cuernos"),"bronce",(.55,.44,.26)); mat(join("CUERDAS_CUERNO",cu,"Cuernos"),"soga",(.66,.54,.36))
def cara():
    eye=[];lid=[];ear=[];EP=[];EB=[];EW=[]
    for s in(1,-1):
        c=Vector(HF((.330*s,-3.205,2.80))); r=.105; out_=Vector((s*.86,-.48,.10)).normalized(); up=(Vector((0,0,1))-out_*out_.z).normalized(); sd=up.cross(out_)
        rows=[[c+(out_*math.cos(b)+(up*math.sin(a)+sd*math.cos(a))*math.sin(b))*r for a in [2*math.pi*j/110 for j in range(110)]] for b in [math.pi*i/70 for i in range(71)]]; o=grid("ey%d~"%s,rows,closeu=True,c="Cuerpo")
        a=cos(o.data)-np.array(c); u=a@np.array(sd)/r; w=a@np.array(up)/r; f=a@np.array(out_)/r; attr(o.data,"pupila",(((np.abs(w)/.17)**3+(np.abs(u)/.52)**3<1)&(f>0)).astype(float)); attr(o.data,"iris",np.clip(1-np.hypot(u,w*1.1)*.9,0,1)*(f>0)); eye.append(o)
        for q,(b0,b1,rr) in enumerate(((R(12),R(112),1.17),(R(-112),R(-28),1.14))): # párpados pesados
            rows=[]
            for i in range(9):
                e=b0+(b1-b0)*i/8 if q==0 else b1+(b0-b1)*i/8; row=[]
                for j in range(19):
                    h=R(-88+176*j/18); tilt=-.42*math.sin(h)*s*(1 if q==0 else .4); v=out_*(math.cos(e+tilt)*math.cos(h))+sd*(math.sin(h)*1.05)+up*(math.sin(e+tilt)*(.35+.65*math.cos(h))); row.append(c+v*(r*rr*(1+.10*(i==0)+.04*math.sin(i*2.2))))
                rows.append(row)
            o=grid("li%d%d~"%(s,q),rows,c="Cuerpo"); lid.append(o)
        # oreja: hoja caída y acanalada
        P=catmull([Vector(HF((x*s,y,z))) for x,y,z in((.36,-2.74,2.93),(.62,-2.70,2.95),(.92,-2.70,2.80),(1.16,-2.74,2.55))],26); rows=[]
        for i,p in enumerate(P):
            k=i/25; t=(P[min(i+1,25)]-P[max(i-1,0)]).normalized(); w=(.055*(1-k)+.17*math.sin(math.pi*min(k*.94+.06,1))**.75); fw=Vector((0,-1,.15)); fw=(fw-t*fw.dot(t)).normalized(); u=t.cross(fw); row=[]
            for j in range(24):
                a=2*math.pi*j/24; x_=math.cos(a); y_=math.sin(a); cup=.55*w*(1-x_*x_)*(-1)+.014*(1 if y_>0 else -1); row.append(p+u*(x_*w)+fw*(cup+w*.3))
            rows.append(row)
        rows.append([P[-1]]*24); o=grid("or%d~"%s,rows,closeu=True,c="Cuerpo"); ear.append(o)
        for q in range(120):
            k=rg.uniform(.04,.96); i_=int(k*25); p=np.array(P[i_]); w=.17*math.sin(math.pi*min(k*.94+.06,1))**.75; e=rg.choice([-1,1,-.5,.4]); up_=np.array([0,-.15,1.0]); p=p+up_*(w*e*.9)+np.array([0,-.05,0]); L=rg.uniform(.16,.34); t=np.linspace(0,1,7)[:,None]; d=np.array([s*.55,-.45,.25*e]); EP.append(p+d*L*t+np.array([0,0,-L*.8])*t**1.8); EB.append(np.tile([0,-1.0,.2],(7,1))); EW.append(rg.uniform(.010,.018))
    tubos("PELO_OREJAS",np.array(EP),np.array(EB),np.array(EW))
    join("OJOS",eye,"Cuerpo"); mat(join("PARPADOS",lid,"Cuerpo"),"cuero",(.25,.26,.32)); mat(join("OREJAS",ear,"Cuerpo"),"cuero",(.25,.26,.32))
    # argolla de la nariz con la soga rota
    c=Vector(HF((0,-4.02,1.985))); ax=Vector(HF((0,-4.0,1.5)))-Vector(HF((0,-4.0,2.0))); ax.normalize(); ar=[c+Vector((math.sin(a)*.155,0,0))+ax*(.15-.155*math.cos(a)) for a in [2*math.pi*j/40 for j in range(40)]]; mat(rope("ARGOLLA",ar,.036,.01,1,c="Cuerpo",closed=True,sides=10),"bronce",(.55,.44,.26))
    b=c+ax*.31; L=[rope("nr0~",catmull([b+Vector((0,.05,.03)),b+Vector((.03,-.05,-.02)),b+Vector((.05,-.03,-.28)),b+Vector((.02,.02,-.62))],40),.034,9,3,c="Cuerpo",sides=6)]
    for q in range(7): L.append(rope("nr%d~"%(q+1),[b+Vector((.02,.02,-.60)),b+Vector((.02+rg.normal(0,.03),.02+rg.normal(0,.03),-.72)),b+Vector((.02+rg.normal(0,.08),.02+rg.normal(0,.08),-.84+rg.normal(0,.04)))],.009,1,1,c="Cuerpo",sides=4))
    mat(join("SOGA_NARIZ",L,"Cuerpo"),"soga",(.66,.54,.36))
def pezunas():
    obs=[]
    for fx,fy,sc in((.70,-1.27,1.0),(.70,1.84,.94)):
        for s in(1,-1):
            for q in(1,-1):
                rows=[];m=30
                for i in range(15):
                    k=i/14; z=.30*(1-k); w=(.098+.032*k)*sc; l=(.150+.085*k)*sc; cy=fy-(.02+.075*k)*sc; row=[]
                    for j in range(m):
                        a=2*math.pi*j/m; X=math.sin(a);Y=-math.cos(a); inner=(X*q<0); x_=w*np.sign(X)*abs(X)**.85*(.72 if inner else 1.12); y_=l*Y*(1.0 if Y>0 else 1.10+.18*k*(1-abs(X))); rid=.006*math.sin(k*26+.6*Y)*(1-k*.3)
                        x0=fx+q*(.112+.004*k)*sc+(-.045*q*max(0,-Y)*k); row.append(Vector(((x0+x_*(1+rid*6)+.012*noise.noise(Vector((a,k*3,fy+q))))*s,cy+y_*(1+rid*4),z+.03*(1-k)*(-Y))))
                    rows.append(row)
                rows.append([Vector((sum(p.x for p in rows[-1])/m,sum(p.y for p in rows[-1])/m,0))]*m); rows.insert(0,[Vector((fx*s+q*s*.05,fy,.36))+(p-Vector((fx*s,fy,p.z)))*.45 for p in rows[0]]); o=grid("pz%d%d%d~"%(int(fy*10),s,q),rows,closeu=True,c="Cuerpo"); attr(o.data,"punta",np.clip(np.repeat(np.linspace(-.1,1.1,len(rows)),m),0,1)); obs.append(o)
                P=[Vector(((fx+q*.10)*s,fy+.20,.42)),Vector(((fx+q*.115)*s,fy+.27,.36)),Vector(((fx+q*.12)*s,fy+.30,.27))]; rows=[[p+Vector((math.cos(a)*r,math.sin(a)*r*.8,0)) for a in [2*math.pi*j/m for j in range(m)]] for p,r in zip(catmull(P,8),(.03,.055,.062,.06,.055,.045,.03,.004))]; o=grid("pd%d%d%d~"%(int(fy*10),s,q),rows,closeu=True,c="Cuerpo"); attr(o.data,"punta",np.repeat(np.linspace(0,1,8),m)); obs.append(o)
    return len(join("PEZUNAS",obs,"Cuerpo").data.vertices)
# ---------- PELAJE ----------
def siembra(a,r,mask):
    """puntos repartidos con separación r(p)"""
    ids=np.nonzero(mask)[0]; rg.shuffle(ids); cell=.10; G={}; keep=[]
    for i in ids:
        p=a[i]; q=r[i]; c=tuple((p/cell).astype(int)); m=int(q/cell)+1; ok=True
        for dx in range(-m,m+1):
            for dy in range(-m,m+1):
                for dz in range(-m,m+1):
                    for j in G.get((c[0]+dx,c[1]+dy,c[2]+dz),()):
                        if ((a[j]-p)**2).sum()<q*q: ok=False; break
                    if not ok: break
                if not ok: break
            if not ok: break
        if ok: keep.append(i); G.setdefault(c,[]).append(i)
    return np.array(keep)
def mechones(name,p0,L,w,flow,n=13,off=.03,grav=1.0,curl=.05,lift=.35,th=.38,seed=0,c="Pelo",tip=.05):
    """mechones en paralelo: siguen la piel peinados por flow y luego cuelgan"""
    N=len(p0); p=p0.astype(np.float32).copy(); nn=nrm(p); g=np.array([0,0,-1.0]); P=np.empty((N,n,3)); BN=np.empty((N,n,3)); ds=(L/(n-1))[:,None]; ph=rg.uniform(0,6.28,N); d=flow-nn*(flow*nn).sum(-1,keepdims=True); d/=np.linalg.norm(d,axis=-1,keepdims=True)+1e-6; side=np.cross(nn,d); d=d+nn*lift; bn=nn.copy()
    p=p-nn*.03
    for i in range(n):
        P[:,i]=p; BN[:,i]=bn; k=i/(n-1); d=d*(1-.30*grav*(.25+k))+g*(.30*grav*(.25+k)); d/=np.linalg.norm(d,axis=-1,keepdims=True); wob=side*(np.sin(ph+k*5.5)*curl)[:,None]; q=p+(d+wob)*ds; s=sdf(q); m=nrm(q); need=np.maximum(off*(.4+k)+.02-s,0)[:,None]; q=q+m*need; dd=(q-p); d=dd/(np.linalg.norm(dd,axis=-1,keepdims=True)+1e-6)*.7+d*.3; near_=np.clip(1-s/.35,0,1)[:,None]; bn=bn*.6+m*.4*near_+bn*.4*(1-near_); bn/=np.linalg.norm(bn,axis=-1,keepdims=True); p=q
    return tubos(name,P,BN,w,th,tip,c)
def tubos(name,P,BN,w,th=.38,tip=.05,c="Pelo"):
    N,n=P.shape[:2]
    T=np.gradient(P,axis=1); T/=np.linalg.norm(T,axis=-1,keepdims=True)+1e-9; F=BN-T*(BN*T).sum(-1,keepdims=True); F/=np.linalg.norm(F,axis=-1,keepdims=True)+1e-9; B=np.cross(T,F); k=np.linspace(0,1,n); wid=(.55+.45*ss(0,.25,k))*(1-(1-tip)*ss(.38,1,k)**1.15); W=w[:,None]*wid[None]
    prof=PROF; S=len(prof); X=np.stack([P+B*(x*W)[...,None]+F*(y*W*th)[...,None] for x,y in prof],2) # N,n,S,3
    vs=X.reshape(-1,3); own=np.stack([B*x*.9+F*(y*1.2+.15) for x,y in prof],2); own/=np.linalg.norm(own,axis=-1,keepdims=True); nor=own*.55+BN[:,:,None,:]*.75; nor/=np.linalg.norm(nor,axis=-1,keepdims=True)
    i,j,u=np.meshgrid(np.arange(N),np.arange(n-1),np.arange(S),indexing="ij"); b=(i*n+j)*S; f=np.stack([b+u,b+S+u,b+S+(u+1)%S,b+(u+1)%S],-1).reshape(-1,4)
    vk.kill(name); me=bpy.data.meshes.new(name); me.vertices.add(len(vs)); me.vertices.foreach_set("co",vs.astype("f").ravel()); me.loops.add(len(f)*4); me.loops.foreach_set("vertex_index",f.astype(np.int32).ravel()); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start",np.arange(0,len(f)*4,4,dtype=np.int32)); me.update(calc_edges=True); o=bpy.data.objects.new(name,me); vk.put(o,c); shade(o)
    ce=np.empty(len(f)*3); no=np.empty(len(f)*3); me.polygons.foreach_get("center",ce); me.polygons.foreach_get("normal",no); ax=P[:,:,:].reshape(N,n,3); mid=((ax[:,:-1]+ax[:,1:])/2)[:,:,None,:].repeat(S,2).reshape(-1,3)
    if ((ce.reshape(-1,3)-mid)*no.reshape(-1,3)).sum()<0: me.flip_normals()
    me.normals_split_custom_set_from_vertices(nor.reshape(-1,3).tolist())
    tn=rg.uniform(0,1,N); attr(me,"tono",np.repeat(tn**2.5*.75,n*S)); attr(me,"punta",np.tile(np.repeat(k,S),N)); return o
def masas():
    a=cos(bpy.data.objects["BUEY"].data); h=HI(np.c_[np.abs(a[:,0]),a[:,1:]].astype(np.float32)); return a,h
ZONAS={}
def pelaje():
    a,h=masas(); x=np.abs(a[:,0]); y,z=a[:,1],a[:,2]; hy,hz=h[:,1],h[:,2]; cara_=(hy<-2.62)&(hz>1.6)&(y<-2.5)&(x<.75); pata=(z<1.45)&~cara_; silla=(y>-.44)&(y<1.38)&(z>2.30)
    # largo por zonas; el pelo largo acaba por encima de la rodilla para que se vean las patas
    L=np.full(len(a),.70); L=np.where(y<-1.5,1.05,L); L=np.where((z>3.4),.55,L); L=np.where((y>1.1)&(z>2.6),.58,L); low=(z<2.45)&(z>1.45); L=np.where(low,.85,L); L*=rg.uniform(.75,1.3,len(a)); L=np.minimum(L,np.maximum(z-(1.06+.18*np.sin(y*3.1)*np.sin(y*7.3+1)),.20))
    w=.030+.030*ss(.3,.95,L); w*=rg.uniform(.7,1.35,len(a)); sep=.092+.045*ss(.3,.95,L)
    fl=np.stack([np.sign(a[:,0])*.25,np.full(len(a),.55),np.full(len(a),-1.0)],1); nk=y<-1.4; fl[nk,1]=.10; tp=(z>3.3); fl[tp,1]=.9; fl[tp,0]=np.sign(a[tp,0])*.8; fl[tp,2]=-.5
    sw=np.array([noise.noise(Vector((float(q[0])*.9,float(q[1])*.9,float(q[2])*.9))) for q in a]); fl[:,1]+=sw*1.3 # remolinos
    m=~cara_&~pata&~silla; i=siembra(a,sep,m); n1=len(i)
    mechones("PELO_CUERPO",a[i],L[i],w[i],fl[i],n=11,curl=.10,lift=.30)
    j=np.repeat(i,1); jp=a[j]+rg.normal(0,.03,(len(j),3)); mechones("PELO_HEBRAS",jp,L[j]*rg.uniform(.8,1.15,len(j)),w[j]*.42,fl[j]+rg.normal(0,.16,(len(j),3)),n=10,off=.06,curl=.16,lift=.42)
    i=siembra(a,np.full(len(a),.27),m&(z<3.6)); mechones("PELO_FINO",a[i],np.minimum(L[i]*1.2,np.maximum(z[i]-.95,.15)),w[i]*.38,fl[i],n=11,off=.10,curl=.18,lift=.75); n2=len(i)
    # crin sobre el espinazo
    cr=(x<.17)&~cara_&(z>2.9)&~silla&(nrm(a.astype(np.float32))[:,2]>.35); i=siembra(a,np.full(len(a),.062),cr); f=np.stack([rg.normal(0,.7,len(i)),np.full(len(i),1.0),np.full(len(i),.1)],1); mechones("CRIN",a[i],rg.uniform(.45,.80,len(i)),rg.uniform(.030,.052,len(i)),f,n=11,off=.10,curl=.12,lift=1.0,grav=.75)
    # pelo corto de la cara, peinado hacia el morro
    hn=nrm(a.astype(np.float32)); ex=np.array(HF((.330,-3.205,2.80))); eye=np.sqrt((x-ex[0])**2+(y-ex[1])**2+(z-ex[2])**2); fc=cara_&(hy>-3.62)&(eye>.21)&(hy<-2.62); i=siembra(a,np.full(len(a),.034),fc); f=np.tile([0,-.75,-.70],(len(i),1)); f[:,0]=np.sign(a[i,0])*.12; mechones("PELO_CARA",a[i],rg.uniform(.17,.30,len(i))*(1-.55*ss(-3.2,-3.6,hy[i])),rg.uniform(.0085,.0150,len(i)),f+rg.normal(0,.10,(len(i),3)),n=6,off=.004,curl=.10,lift=.06,th=.30)
    # patas: calzas de pelo y espolones
    up=(z<1.75)&(z>.50)&~cara_; i=siembra(a,np.full(len(a),.070),up); Lp=np.minimum(rg.uniform(.24,.40,len(i)),np.maximum(z[i]-.45,.10)); f=np.tile([0,.25,-1.0],(len(i),1)); mechones("PELO_PATAS",a[i],Lp,rg.uniform(.022,.036,len(i)),f,n=7,lift=.18,off=.01); 
    ft=(z<.60)&(z>.40); i=siembra(a,np.full(len(a),.062),ft); f=np.tile([0,.10,-1.0],(len(i),1)); f[:,0]=np.sign(a[i,0])*0; mechones("PELO_CASCOS",a[i],rg.uniform(.20,.32,len(i)),rg.uniform(.026,.042,len(i)),f,n=8,lift=.75,off=.05)
    # flequillo entre los cuernos, barba y mejillas
    fr=(hy<-2.62)&(hz>3.02)&(x<.34)&(hy>-3.12); i=siembra(a,np.full(len(a),.052),fr); f=np.stack([a[i,0]*1.1,np.full(len(i),-1.0),np.full(len(i),-.9)],1); mechones("FLEQUILLO",a[i],rg.uniform(.42,.74,len(i)),rg.uniform(.022,.040,len(i)),f,n=12,off=.045,lift=.55,curl=.07)
    bb=(hy<-2.75)&(hy>-3.62)&(hz<2.18)&(x<.30)&(nrm(a.astype(np.float32))[:,2]<-.35); i=siembra(a,np.full(len(a),.052),bb); f=np.tile([0,.35,-1.0],(len(i),1)); mechones("BARBA",a[i],rg.uniform(.34,.62,len(i)),rg.uniform(.020,.034,len(i)),f,n=10,curl=.12)
    ck=(hy>-3.05)&(hy<-2.60)&(hz<2.75)&(hz>2.1)&(x>.24)&(y<-2.4); i=siembra(a,np.full(len(a),.062),ck); f=np.stack([np.sign(a[i,0])*.3,np.full(len(i),.6),np.full(len(i),-1.0)],1); mechones("MEJILLAS",a[i],rg.uniform(.34,.55,len(i)),rg.uniform(.022,.036,len(i)),f,n=10)
    return n1,n2
def cola():
    P=catmull([(0,2.52,3.30),(0,2.78,3.12),(.05,2.92,2.70),(.12,2.96,2.20),(.16,2.98,1.80)],50); rows=[]
    F=frame(P)
    for i,p in enumerate(P): k=i/49; r=.13-.075*k; t,N,B=F[i]; rows.append([p+(N*math.cos(a)+B*math.sin(a))*r for a in [2*math.pi*j/16 for j in range(16)]])
    o=grid("COLA",rows,closeu=True,c="Pelo"); PP=[];BB=[];WW=[]; n=13
    for q in range(230):
        k=rg.uniform(.05,1)**.7; p=np.array(P[int(k*49)]); an=rg.uniform(0,6.28); d=np.array([math.cos(an),math.sin(an),0]); L=rg.uniform(.28,.42) if k<.55 else rg.uniform(.60,1.10); sp=rg.uniform(.05,.10) if k<.55 else rg.uniform(.08,.20); t=np.linspace(0,1,n)[:,None]
        PP.append(p+d*(sp*np.sin(np.minimum(t*2.6,math.pi*.86))+.03)+np.array([0,0,-L])*t+np.array([.03*math.sin(an*3),.05,0])*np.sin(t*5+an)*.6); BB.append(np.tile(d,(n,1))); WW.append(rg.uniform(.022,.042))
    tubos("PELO_COLA",np.array(PP),np.array(BB),np.array(WW)); attr(o.data,"tono",np.full(len(o.data.vertices),.3)); attr(o.data,"punta",np.zeros(len(o.data.vertices)))
def ojo_mat():
    m=bpy.data.materials.get("ojo") or bpy.data.materials.new("ojo"); m.use_nodes=True; T=m.node_tree; T.nodes.clear(); N=T.nodes.new; K=T.links.new
    a=N("ShaderNodeAttribute"); a.attribute_name="iris"; b=N("ShaderNodeAttribute"); b.attribute_name="pupila"; r=N("ShaderNodeValToRGB"); e=r.color_ramp; e.elements[0].position=.10; e.elements[0].color=(.10,.004,.004,1); e.elements[1].position=.95; e.elements[1].color=(1,.42,.08,1); x=e.elements.new(.45); x.color=(.62,.035,.012,1); K(a.outputs["Fac"],r.inputs[0]); mx=N("ShaderNodeMix"); mx.data_type="RGBA"; K(b.outputs["Fac"],mx.inputs[0]); K(r.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(.03,.0,.002,1); em=N("ShaderNodeEmission"); em.inputs[1].default_value=1.35; K(mx.outputs[2],em.inputs[0]); o=N("ShaderNodeOutputMaterial"); K(em.outputs[0],o.inputs[0]); return m
def setm(o,m): o.data.materials.clear(); o.data.materials.append(bpy.data.materials[m])
def morro():
    """más malla y arrugas de cuero en el morro"""
    o=bpy.data.objects["BUEY"]; a,h=masas(); mz=(h[:,1]<-3.40)&(h[:,2]<2.75)&(h[:,2]>1.5)&(np.abs(a[:,0])<.7); bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); ed_=[e for e in bm.edges if mz[e.verts[0].index] and mz[e.verts[1].index]]; bmesh.ops.subdivide_edges(bm,edges=ed_,cuts=2,use_grid_fill=True); bm.to_mesh(o.data); bm.free(); shade(o)
    a,h=masas(); mz=ss(-3.44,-3.58,h[:,1])*(h[:,2]<2.7)*(h[:,2]>1.4)*(np.abs(a[:,0])<.7); I=np.nonzero(mz>0)[0]; N=nrm(a[I].astype(np.float32)); D=np.zeros(len(a)); T=np.zeros(len(a)); H=h[I]
    for k,i in enumerate(I):
        x,y,z=H[k]; w=noise.noise(Vector((x*5,y*5,z*5))); u=(z*1.0-y*.95)*21+w*2.6+abs(x)*5.5; cr=max(0,1-abs(math.sin(u))/.30)*(1-ss(-3.72,-3.86,y))*(1 if z>2.08 else .35); v1=noise.voronoi(Vector((float(a[i,0])*34,float(a[i,1])*34,float(a[i,2])*34)))[0]; pore=min((v1[1]-v1[0])/.16,1); pad=float(ss(-3.80,-3.90,y)*ss(1.90,1.98,z)); D[i]=(-.016*cr+.006*pore*(.35+.65*pad)-.003)*mz[i]; T[i]=max(cr*.75,(1-pore)*(.35+.5*pad))*mz[i]
    a[I]+=N*D[I][:,None]; setcos(o.data,a); attr(o.data,"arruga",T); attr(o.data,"trufa",np.where(mz>0,ss(-3.80,-3.90,h[:,1])*ss(1.88,1.97,h[:,2])*ss(2.34,2.24,h[:,2]),0))
    # bigotes
    P=[];B_=[];W=[]
    for s in(1,-1):
        for q in range(16):
            p=np.array([s*rg.uniform(.16,.26),rg.uniform(-3.88,-3.62),rg.uniform(1.86,2.06)]); p=np.array(HF(p)); n_=nrm(p[None])[0]; p=p-n_*float(sdf(p[None])[0]); L=rg.uniform(.20,.42); t=np.linspace(0,1,9)[:,None]; P.append(p+n_*L*t*(1-.3*t)+np.array([0,.05,-L*.75])*t**2); B_.append(np.tile([0,0,1.0],(9,1))); W.append(.0065)
    tubos("BIGOTES",np.array(P),np.array(B_),np.array(W),th=.8)
def pintura():
    b=bpy.data.objects["BUEY"]; a,h=masas(); x=np.abs(a[:,0]); hy,hz=h[:,1],h[:,2]; mz=ss(-3.52,-3.74,hy-.0)*(hz<2.7)*(hz>1.4); eye=np.exp(-(((x-HF((.33,-3.2,2.8))[0])/.16)**2+((a[:,1]-HF((.33,-3.2,2.8))[1])/.20)**2+((a[:,2]-HF((.33,-3.2,2.8))[2])/.17)**2)); attr(b.data,"morro",mz); attr(b.data,"ojera",np.clip(eye*1.2,0,1)); shin=ss(1.0,.5,a[:,2]); attr(b.data,"cana",shin*.8)
    S=dict(shade=(.57,.55,.66),deep=(.34,.31,.44),aodist=.22,scale=3)
    pintar("cuero",(.20,.215,.25),var=.16,streak=(1,1,.35),brush=.14,mascaras=(("cana",(.17,.175,.21)),("morro",(.36,.30,.33)),("trufa",(.17,.14,.17)),("arruga",(.12,.09,.11)),("ojera",(.13,.10,.14))),**S)
    pintar("pelo_buey",PB,var=.14,streak=(1.6,1.6,.22),brush=.12,light=(1.16,1.14,1.08),mascaras=(("punta",PT),("tono",(.20,.19,.215))),**S)
    S2=dict(S,scale=6); pintar("cuerno",(.24,.20,.20),var=.22,streak=(1,1,1),mascaras=(("punta",(.86,.77,.60)),("surco",(.13,.10,.11))),**S2); pintar("pezuna",(.16,.14,.17),var=.2,mascaras=(("punta",(.36,.31,.30)),),spec=.3,**S2)
    pintar("soga",(.70,.57,.38),var=.16,**S2); pintar("tela_vieja",(.84,.75,.57),var=.14,**S2); pintar("bronce",(.58,.47,.27),var=.24,spec=.7,**S2); ojo_mat()
    setm(b,"cuero"); setm(bpy.data.objects["CUERNOS"],"cuerno"); setm(bpy.data.objects["PEZUNAS"],"pezuna"); setm(bpy.data.objects["OJOS"],"ojo")
    for o in bpy.data.collections["Pelo"].objects: setm(o,"pelo_buey")
    for o in(bpy.data.objects["OREJAS"],bpy.data.objects["PARPADOS"]):
        for n in("cana","morro","arruga","trufa"): attr(o.data,n,np.zeros(len(o.data.vertices)))
        attr(o.data,"ojera",np.full(len(o.data.vertices),.55 if o.name=="PARPADOS" else .1))
    bpy.data.materials["tela_vieja"].use_backface_culling=False
def lineas():
    T={"BUEY":.010,"PELO_CUERPO":.0045,"PELO_HEBRAS":.0032,"PELO_CARA":.0022,"PELO_PATAS":.0035,"BARBA":.004,"MEJILLAS":.004,"FLEQUILLO":.0045,"PELO_COLA":.0045,"CRIN":.0045,"BIGOTES":.0012,"PELO_OREJAS":.0028,"CUERNOS":.011,"PELO_FINO":.004,"PELO_CASCOS":.004,"CUERDAS_CUERNO":.004,"CAMPANAS_CUERNO":.005,"SOGA_NARIZ":.004,"TIRAS_CUERNO":.005,"OJOS":0}
    for cn in("Cuerpo","Pelo","Cuernos"):
        for o in bpy.data.collections[cn].objects:
            if o.type=="MESH" and T.get(o.name,.0065): contorno(o,T.get(o.name,.0065),.006 if o.name in("TIRAS_CUERNO","PARPADOS") else 0)
