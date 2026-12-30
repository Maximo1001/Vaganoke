
from pers_a import *
PELO=(0.55,0.37,0.22); CAPA=(0.72,0.56,0.39); PANU=(0.93,0.77,0.38)
rng=np.random.default_rng(11)
def lock(name,P,w,th,n=22,tip=0.08,root=0.55,flat=None,twist=0.0):
    """mechón: tubo aplanado con nervio y punta fina"""
    path=catmull(P,n); rows=[]; N=Vector(flat) if flat else None
    for i,p in enumerate(path):
        k=i/(n-1); t=(path[min(i+1,n-1)]-path[max(i-1,0)]).normalized()
        if N is None: N=t.orthogonal()
        N=(N-t*N.dot(t)).normalized(); B=t.cross(N); a=twist*k; n2=N*math.cos(a)+B*math.sin(a); b2=t.cross(n2)
        s=(root+(1-root)*float(ss(0,0.3,k)))*(1-(1-tip)*float(ss(0.45,1.0,k))**1.2)
        rows.append([p+b2*(x*w*s)+n2*(y*th*s) for x,y in[(-1,0),(-0.55,0.75),(-0.18,0.62),(0,1.0),(0.25,0.65),(0.6,0.7),(1,0),(0,-0.6)]])
    return grid(name,rows,closeu=True)
def pelo():
    hd=bvh("COL_cuerpo"); C=Vector((0,-0.045,1.635)); obs=[]
    def S(az,el,up=0.006):
        d=Vector((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el))); return C+d*(out(hd,C,d,0.16,0.095)+up)
    # casquete
    rows=[[S(2*math.pi*i/56, R(88-j*7.0) if True else 0, 0.004) for i in range(56)] for j in range(9)]; obs.append(grid("p0~",rows,closeu=True))
    tie=Vector((0.0,0.082,1.505))
    # mechones de la coronilla a la coleta, por capas
    for L,(cnt,up,w) in enumerate([(26,0.008,0.017),(20,0.013,0.014)]):
        for i in range(cnt):
            f=(i+0.5)/cnt*2-1; az=f*R(104)+rng.normal(0,.03); e0=R(48+22*rng.random()); P=[S(az*0.8,e0,up),S(az*0.97,R(22),up+.004),S(az*0.93,R(-4),up+.004),S(az*0.62,R(-28),up+.004),tie+Vector((math.sin(az)*0.018,rng.uniform(-.004,.012),rng.uniform(-.008,.010)))]
            obs.append(lock("p1%d_%d~"%(L,i),P,w,0.006,flat=(S(az,0)-C),n=20,tip=0.45))
    # coleta larga y suelta
    for i in range(46):
        a=rng.uniform(0,2*math.pi); r=rng.random()**.5; x=math.cos(a)*r; y=math.sin(a)*r; L=rng.choice([.34,.42,.48,.52])*rng.uniform(.95,1.05)
        P=[tie+Vector((x*.013,y*.010,0.012)),tie+Vector((x*.030,0.030+y*.02,-0.050)),tie+Vector((x*.045+.01,0.052+y*.022,-L*.40)),tie+Vector((x*.058+.022,0.060+y*.028,-L*.72)),tie+Vector((x*.034+.030+rng.normal(0,.006),0.085+y*.02+rng.normal(0,.006),-L))]
        obs.append(lock("p2%d~"%i,P,rng.uniform(.015,.024),.008,flat=(x,y+.4,0),n=26,twist=rng.normal(0,.7)))
    # mechones de los lados y flequillo
    for sx in(1,-1):
        for i in range(9):
            az=R(180-sx*(62+i*7+rng.uniform(-2,2))); L=[.30,.27,.33,.25,.29,.20,.23,.15,.17][i]*rng.uniform(.9,1.1); A=S(az,R(34),.008); B=S(az,R(6),.010); D=S(az,R(-14),.014); o=Vector((D.x-C.x,D.y-C.y,0)).normalized()
            P=[A,B,D,Vector((D.x,D.y,D.z))+o*.012+Vector((0,-.004,-L*.42)),D+o*(.022+rng.normal(0,.006))+Vector((sx*rng.normal(0,.008),-.010,-L*.78)),D+o*(.012+rng.normal(0,.012))+Vector((sx*rng.normal(.004,.012),-.018,-L))]
            obs.append(lock("p3%d_%d~"%(sx,i),P,rng.uniform(.011,.017),.006,flat=o,n=24,twist=rng.normal(0,.6)))
    for i in range(13):
        f=(i+.5)/13*2-1; az=R(180)+f*R(52); L=rng.uniform(.035,.075); A=S(az,R(56),.008); B=S(az,R(34),.013); D=S(az,R(18),.018); P=[A,B,D,D+Vector((f*.014+rng.normal(0,.006),-.006,-L*.6)),D+Vector((f*.022+rng.normal(0,.010),.002,-L))]
        obs.append(lock("p4%d~"%i,P,rng.uniform(.008,.012),.0045,flat=(D-C),n=16))
    o=join("PELO",obs); mat(o,"pelo",PELO)
    c=[rope("q%d~"%j,[tie+Vector((math.sin(2*math.pi*i/30)*.021,math.cos(2*math.pi*i/30)*.019+.003,-.004-j*.0065)) for i in range(30)],.0042,9,2,closed=True) for j in range(4)]
    for s in(1,-1): c.append(rope("qt%d~"%s,catmull([tie+Vector((s*.018,.018,-.012)),tie+Vector((s*.040,.050,-.03)),tie+Vector((s*.050,.070,-.10)),tie+Vector((s*.045+.01,.078,-.17))],26),.0034,9,2))
    mat(join("LAZO",c),"oscuro",OSC)
def pelo_fuera():
    t=bvh("CAPA","PANUELO"); o=bpy.data.objects["PELO"]; a=cos(o.data); 
    z=a[:,2]; back=a[:,1]>0.055; k=ss(1.51,1.44,z)
    a[:,1]+=np.where(back,k*.030,0); a[:,0]=np.where(back,a[:,0]*(1+.35*k),a[:,0])
    fr=(~back)&(z<1.56); kk=ss(1.56,1.47,z); sg=np.sign(a[:,0]); a[:,1]-=np.where(fr,kk*.055,0); a[:,0]+=np.where(fr,sg*kk*.012,0)
    for i,p in enumerate(a):
        if z[i]>1.53: continue
        P=Vector(p); q,n,_,_=t.find_nearest(P,.12)
        if q is None: continue
        r=Vector((p[0]*.5,p[1]-.0,0)).normalized() if back[i] else Vector((p[0]*.35,-1,0)).normalized()
        h=t.ray_cast(P+r*.25,-r,.25)
        if h[0] is not None and (h[0]-P).dot(r)>-.010: a[i]=h[0]+r*(.010+.006*((i//8)%5)/5)
    v=a.reshape(-1,8,3); setcos(o.data,a)
    e=edges(o.data); m=z<1.55; setcos(o.data,smooth(a,e,3,m,.35)); o=bpy.data.objects["LAZO"]; a=cos(o.data); a[:,1]+=.034*ss(1.50,1.44,a[:,2])+.004; setcos(o.data,a)
def capa():
    NU,NV=200,46; v=[];f=[]
    for j in range(NV):
        k=j/(NV-1)
        for i in range(NU):
            u=i/(NU-1); th=R(-158+316*u) # abierta delante; 0 = espalda
            back=float(ss(1.9,0.4,abs(th))); left=float(ss(0.2,1.4,th)); L=0.30+0.20*back+0.10*left
            L*=1+0.05*noise.noise(Vector((u*30,1,0)))+0.03*noise.noise(Vector((u*90,1,0)))
            r=0.098+k*L*0.93; z=1.500-0.33*k*L-0.012*math.sin(th)*0; r2=1+0.03*k*math.sin(th*9+.5)
            v.append((r*r2*math.sin(th)*1.12,-0.005+r*r2*math.cos(th)*0.92,z+0.02*k))
    for j in range(NV-1):
        for i in range(NU-1): f.append((j*NU+i,(j+1)*NU+i,(j+1)*NU+i+1,j*NU+i+1))
    o=mesh("CAPA",v,f); a=cos(o.data); pin=np.repeat(np.where(np.arange(NV)<3,1.0,0.0),NU)
    for n in("TUNICA","FAJIN","FALDON"): collider(n,0.004)
    sim(o,pin,frames=48,shrink=0.0,bend=1.2,stiff=18,quality=6,cols=("COL_cuerpo","TUNICA","FAJIN","FALDON"),dist=0.006,mass=0.3)
    b=boundary(o.data); setcos(o.data,smooth(cos(o.data),edges(o.data),2,~b)); mat(o,"capa",CAPA)
def panuelo():
    t=bvh("CAPA","TUNICA"); obs=[]
    for b,(zc,rr,h,ph) in enumerate([(1.478,.108,.050,.3),(1.505,.094,.046,2.2),(1.488,.116,.044,4.0)]):
        N=170;rows=[]
        for q in range(40):
            ang=2*math.pi*q/40; row=[]
            for i in range(N):
                th=2*math.pi*i/N; fold=1+0.17*math.sin(ang*4+1.4*math.sin(th*2+b)+b)+0.10*math.sin(ang*7-1.2*math.sin(th*3)+b*2)+.07*math.sin(th*5+b); d=Vector((math.sin(th)*1.0,math.cos(th)*.92,0)); z=zc+0.016*math.sin(th+ph)-0.030*max(0,-math.cos(th))**2
                row.append(Vector((0,-0.018,z))+d*(rr+.017*fold*math.cos(ang)+0.010*max(0,-math.cos(th)))+Vector((0,0,h*.5*fold*math.sin(ang))))
            rows.append(row)
        obs.append(grid("pa%d~"%b,rows,closeu=True,closev=True))
    # puntas largas al viento, por la espalda
    for s,(L,x) in enumerate([(.62,.085),(.50,.120)]):
        n=80;m=21;rows=[]; P=catmull([(x,.075,1.492),(x+.03,.125,1.47),(x+.06,.20,1.41),(x+.10,.29,1.335),(x+.13,.29+L*.25,1.285-s*.03),(x+.18,.29+L*.5,1.27-s*.07)],n)
        for i,p in enumerate(P):
            k=i/(n-1); w=.020+.034*float(ss(0,.5,k)); T=(P[min(i+1,n-1)]-P[max(i-1,0)]).normalized(); B=(Vector((.25,0,1))-T*T.z).normalized(); NN=T.cross(B); rows.append([p+B*(w*(j/(m-1)*2-1))+NN*(.014*k*math.sin(k*11+j*.2)+.0065*math.cos(j*.95+1.5*math.sin(k*5))*(1-k*.45))+T*(.018*k**8*noise.noise(Vector((j*.9,s,0)))) for j in range(m)])
        o=grid("pt%d~"%s,rows); obs.append(o)
    o=join("PANUELO",obs); mat(o,"panuelo",PANU)
def nudo():
    obs=[]; y0=-0.158; c=Vector((-0.075,-0.150,1.100))
    rows=[]
    for q in range(12):
        a=2*math.pi*q/12; rows.append([c+Vector((.026*math.sin(math.pi*i/16)*math.cos(a)*(1+.12*math.sin(i*1.3)),-.020*math.sin(math.pi*i/16)*max(math.sin(a),-.4)*(1+.15*math.sin(a*3+i)),.034*math.cos(math.pi*i/16))) for i in range(17)])
    obs.append(grid("n0~",rows,closev=True))
    t=bvh("FALDON","FAJIN","PANTALON")
    for s,(L,dx) in enumerate([(.36,-.030),(.29,.022),(.25,-.060)]):
        n=44;m=7;P=catmull([c+Vector((dx*.2,-.006,-.012)),c+Vector((dx*.6,-.018,-.08)),c+Vector((dx,-.030,-L*.55)),c+Vector((dx*1.4,-.040,-L))],n); Q=[]
        for p in P:
            h=t.ray_cast(Vector((p.x,-.6,p.z)),Vector((0,1,0))); y=h[0].y-.010-.006*s if h[0] and h[0].y<0.05 else p.y; Q.append(Vector((p.x,min(y,p.y),p.z)))
        A=np.array(Q); 
        for _ in range(12): A[1:-1]=A[1:-1]*.4+(A[:-2]+A[2:])*.3
        rows=[]
        for i,p in enumerate(A):
            k=i/(n-1); w=.012+.012*float(ss(0,.35,k)); rows.append([Vector(p)+Vector((w*(j/(m-1)*2-1),-.005*math.cos((j/(m-1)*2-1)*4+k*3)-.004*math.sin(k*9),.010*k**10*noise.noise(Vector((j*1.9,s,3))))) for j in range(m)])
        obs.append(grid("n%d~"%(s+1),rows))
    mat(join("NUDO",obs),"oscuro",OSC)
def katana():
    vk.kill("KATANA"); 
    # coordenadas propias: x a lo largo, hacia la punta; curva suave
    cur=lambda x:-0.030*(1-((x-.36)/.36)**2)
    CP=lambda x:Vector((x,0,cur(x)))
    def oval(name,x0,x1,n,ry,rz,c="Espada",end=True,ring=20):
        rows=[]
        for i in range(n):
            k=i/(n-1);x=x0+(x1-x0)*k; s=1.0
            if end and k>.96: s=math.sqrt(max(0.0,1-((k-.96)/.04)**2))*.98+.02
            rows.append([CP(x)+Vector((0,ry*s*math.cos(2*math.pi*j/ring),rz*s*math.sin(2*math.pi*j/ring))) for j in range(ring)])
        return grid(name,rows,closeu=True,c=c)
    v=oval("e0~",0,.76,60,.0125,.0195); mat(v,"laca",(.20,.13,.10))
    rs=[]
    for x in(.015,.13,.16): 
        rs.append(rope("e1%d~"%int(x*1000),[CP(x)+Vector((0,.0145*math.cos(2*math.pi*j/36),.0215*math.sin(2*math.pi*j/36))) for j in range(36)],.0036,12,2,closed=True,c="Espada"))
    n=60; rs.append(rope("e2~",[CP(.13+.03*i/n)+Vector((0,.0145*math.cos(i*.9),.0215*math.sin(i*.9))) for i in range(n)],.0030,30,2,c="Espada"))
    for s in(1,-1): rs.append(rope("e3%d~"%s,catmull([CP(.145)+Vector((0,.012,.016)),CP(.150+.01*s)+Vector((0,.022,.045)),CP(.165+.02*s)+Vector((0,.026,.11)),CP(.185+.025*s)+Vector((0,.022,.19+.02*s))],40),.0034,16,2,c="Espada"))
    cu=join("e4~",rs,"Espada"); mat(cu,"cuerda_clara",(.90,.80,.55))
    # rejilla de viento de la vaina: tres anillos de metal
    me=[]
    for x,w in((.0,.012),(.30,.008),(.52,.008),(.745,.022)):
        rows=[[CP(x+w*q)+Vector((0,(.0125+.0022*b)*math.cos(2*math.pi*j/28),(.0195+.0022*b)*math.sin(2*math.pi*j/28))) for j in range(28)] for q,b in((0,0),(0,1),(.5,1.25),(1,1),(1,0))]; me.append(grid("e5%d~"%int(x*1000),rows,closeu=True,c="Espada"))
    aros=join("e5~",me,"Espada"); mat(aros,"bronce",(.62,.47,.25)); me=[]
    # guarda calada con cuatro volutas de viento
    prof=[]; ro=.039; T=.0052; nn=96
    out_=[(ro*(1+.045*math.cos(4*a))*math.cos(a),ro*(1+.045*math.cos(4*a))*math.sin(a)) for a in [2*math.pi*i/nn for i in range(nn)]]
    cu_=bpy.data.curves.new("g~","CURVE"); cu_.dimensions="2D"; cu_.fill_mode="BOTH"; cu_.extrude=T/2; cu_.bevel_depth=.0008
    def spl(pts):
        sp=cu_.splines.new("POLY"); sp.points.add(len(pts)-1); sp.use_cyclic_u=True
        for i,(x,y) in enumerate(pts): sp.points[i].co=(x,y,0,1)
    spl(out_); spl([(.0085*math.cos(2*math.pi*i/24),.0145*math.sin(2*math.pi*i/24)) for i in range(24)])
    for q in range(8):
        a0=q*math.pi/4; inn=[];ou=[]
        for i in range(12):
            k=i/11; r=.0185+.0135*k; an=a0+1.0*k**1.3; w=.0021*math.sin(math.pi*min(max(k,.08),.95))**.6; tx=an+math.pi/2+.6; inn.append((r*math.cos(an)-w*math.cos(tx),r*math.sin(an)-w*math.sin(tx))); ou.append((r*math.cos(an)+w*math.cos(tx),r*math.sin(an)+w*math.sin(tx)))
        spl(inn+ou[::-1])
    go=bpy.data.objects.new("g~",cu_); vk.put(go,"Espada"); bpy.context.view_layer.update(); gm=bpy.data.meshes.new_from_object(go.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(go); 
    g=bpy.data.objects.new("e6~",gm); vk.put(g,"Espada"); a=cos(gm); setcos(gm,np.c_[a[:,2]-.008,a[:,0],a[:,1]+cur(0)])
    for x,w in((-.030,.018),(-.262,.016)):
        rows=[[CP(x+w*q)+Vector((0,(.0128+.002*b)*math.cos(2*math.pi*j/28),(.0178+.002*b)*math.sin(2*math.pi*j/28))) for j in range(28)] for q,b in((0,-6 if x<-.2 else 0),(0,.9),(.5,1.2),(1,1),(1,0))]; me.append(grid("e7%d~"%int(-x*1000),rows,closeu=True,c="Espada"))
    m=join("e8~",me+[g],"Espada"); mat(m,"bronce",(.62,.47,.25))
    # empuñadura con trenzado de rombos
    CP0=CP; h=oval("e9~",-.250,-.012,24,.0112,.0162,end=False); mat(h,"piel_raya",(.93,.89,.78)); tr=[]
    for s in(1,-1):
        for ph in(0,math.pi):
            n=190; path=[];nor=[]
            for i in range(n):
                k=i/(n-1); a=s*k*math.pi*11+ph; r=1+.0016/.0112*(1+.5*math.sin(k*math.pi*22*s)*s); path.append(CP(-.247+.234*k)+Vector((0,.0118*r*math.cos(a),.0168*r*math.sin(a)))); nor.append(Vector((0,math.cos(a),math.sin(a)*.7)))
            tr.append(ribbon("t%d%d~"%(s,int(ph)),path,nor,.0072,.0017,c="Espada",prof=[(-1,0),(-.8,.9),(0,1.1),(.8,.9),(1,0)]))
    tr=join("e10~",tr,"Espada"); mat(tr,"trenza",(.36,.24,.16))
    # hoja calada (se ve al desenvainar)
    n=80; rows=[]
    for i in range(n):
        k=i/(n-1); x=.735*k; tipk=float(ss(.93,1,k)); H=.0145*(1-.14*k); zt=H*(1); zb=-H+2*H*tipk**1.6*.97; w=.0030*(1-.25*k)*(1-.9*tipk); c=CP(x); rows.append([c+Vector((0,0,-zb if False else zt)),c+Vector((0,w,zt-.35*(zt-zb))),c+Vector((0,w*.8,zb+.32*(zt-zb))),c+Vector((0,0,zb)),c+Vector((0,-w*.8,zb+.32*(zt-zb))),c+Vector((0,-w,zt-.35*(zt-zb)))])
    # filo hacia abajo de la curva: se invierte en z al montar
    hoja=grid("HOJA",rows,closeu=True,c="Espada"); mat(hoja,"acero",(.80,.83,.84))
    cut=[]
    for q in range(5):
        x=.075+q*.034; rows=[[CP(x+(.0105*math.cos(b)))+Vector((0,y,.0042+.0024*math.sin(b))) for b in [2*math.pi*j/14 for j in range(14)]] for y in(-.01,.01)]; oo=grid("k%d~"%q,rows,closeu=True,c="Espada"); bm=bmesh.new(); bm.from_mesh(oo.data); bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(oo.data); bm.free(); cut.append(oo)
    bm=bmesh.new(); bm.from_mesh(hoja.data); bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(hoja.data); bm.free()
    k=join("k~",cut,"Espada"); mo=hoja.modifiers.new("B","BOOLEAN"); mo.operation="DIFFERENCE"; mo.object=k; mo.solver="EXACT"; bpy.context.view_layer.update(); nm=bpy.data.meshes.new_from_object(hoja.evaluated_get(bpy.context.evaluated_depsgraph_get())); hoja.modifiers.clear(); hoja.data=nm; bpy.data.objects.remove(k)
    vaina=join("VAINA",[v,cu,aros],"Espada"); puno=join("PUNO",[h,m,tr],"Espada")
    e=bpy.data.objects.get("ESPADA_CTRL") or bpy.data.objects.new("ESPADA_CTRL",None); vk.put(e,"Espada"); e.empty_display_size=.05
    for o in(vaina,puno,hoja): o.parent=e
    A=Vector((.165,-.150,1.118)); B=Vector((.245,.52,.855)); X=(B-A).normalized(); Z=(Vector((0,0,-1))-X*X.dot(Vector((0,0,-1)))).normalized(); Y=Z.cross(X); from mathutils import Matrix
    e.matrix_world=Matrix.Translation(A)@Matrix((X,Y,Z)).transposed().to_4x4()
def bolsa():
    c=Vector((-.215,.055,.985)); t=bvh("FALDON","FAJIN","PANTALON"); obs=[]
    def sup(sx,sy,sz,n,e=.45,sag=.0):
        rows=[]
        sg=lambda a,e:math.copysign(abs(a)**e,a)
        for j in range(17):
            b=-math.pi/2+math.pi*j/16; rows.append([Vector((sx*sg(math.cos(b),e)*sg(math.cos(a),e),sy*sg(math.cos(b),e)*sg(math.sin(a),e)*(1+sag*(-math.sin(b))),sz*sg(math.sin(b),e)+.004*noise.noise(Vector((math.cos(a)*3,math.sin(a)*3,b*2+n)))))for a in [2*math.pi*i/40 for i in range(40)]])
        return rows
    M=lambda rows:[[c+Vector((p.x+.10*(p.z)*.15,p.y,p.z)) for p in r] for r in rows]
    b=grid("b0~",M(sup(.040,.085,.075,1,.5,.10)),closeu=True); mat(b,"bolsa",(.58,.42,.27))
    fl=[]
    for i in range(20):
        k=i/19; a=k*2.35; row=[]
        for j in range(15):
            y=(j/14*2-1)*.088*(1-.10*k**3); x=.036-.080*min(a/1.2,1) if a<1.2 else -.045-.003*math.sin((a-1.2)*3); z=.077+.004*math.sin(min(a/1.2,1)*math.pi) if a<1.2 else .077-(a-1.2)*.078*(1-.25*(abs(y)/.088)**3); row.append(c+Vector((x-.002*math.sin(j),y,z)))
        fl.append(row)
    f=grid("b1~",fl); mat(f,"capa_osc",(.46,.32,.21)); s=f.modifiers.new("S","SOLIDIFY"); s.thickness=.004; s.offset=1
    # correa cruzada
    tt=bvh("TUNICA","FAJIN","COL_cuerpo"); P=catmull([(-.205,-.02,1.06),(-.150,-.125,1.16),(-.04,-.165,1.27),(.075,-.12,1.40),(.125,-.01,1.475),(.09,.09,1.40),(-.02,.125,1.27),(-.13,.105,1.15),(-.205,.10,1.055)],110); A=[];N=[]
    for p in P:
        d=Vector((p.x,p.y+.02,.0 if p.z<1.42 else .12)).normalized(); q,n,_,_=tt.find_nearest(p); n=n if n.dot(d)>0 else -n; A.append(tuple(q+n*.004 if (q-p).length<.05 else p)); N.append((n*.6+d*.6).normalized())
    A=np.array(A)
    for _ in range(12): A[1:-1]=A[1:-1]*.4+(A[:-2]+A[2:])*.3
    st=ribbon("b2~",[Vector(p) for p in A],N,.026,.0035); mat(st,"capa_osc",(.46,.32,.21))
    # cierre de hueso y calabaza de agua
    k=rope("b3~",[c+Vector((-.052,-.018,-.022)),c+Vector((-.055,0,-.020)),c+Vector((-.052,.018,-.022))],.008,.1,1,sides=8); mat(k,"crema",CREMA)
    g=Vector((-.185,.150,.985)); pr=[(0,.085),(.007,.085),(.008,.070),(.016,.062),(.026,.045),(.028,.032),(.020,.016),(.022,.006),(.038,-.016),(.044,-.040),(.038,-.062),(.020,-.076),(0,-.079)]; pp=catmull([(r,0,z) for r,z in pr],40)
    ca=grid("b4~",[[g+Vector((p.x*math.cos(2*math.pi*i/28),p.x*math.sin(2*math.pi*i/28),p.z)) for i in range(28)] for p in pp],closeu=True); mat(ca,"calabaza",(.76,.52,.26))
    co=[rope("b5%d~"%j,[g+Vector((.0215*math.cos(2*math.pi*i/30),.0215*math.sin(2*math.pi*i/30),.012-.006*j)) for i in range(30)],.0036,9,2,closed=True) for j in range(2)]+[rope("b6~",catmull([g+Vector((.02,0,.012)),g+Vector((.03,-.01,.06)),Vector((-.150,.09,1.10))],20),.0034,7,2)]; co=join("b7~",co); mat(co,"cuerda",(.55,.40,.26))
    bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(f.evaluated_get(bpy.context.evaluated_depsgraph_get())); f.modifiers.clear(); f.data=me
    join("BOLSA",[b,f,st,k,ca,co])
def foto():
    vk.sheet("06_completo",[dict(az=0),dict(az=38),dict(az=90),dict(az=180)],dist=4.6,target=(0,0,0.9),w=640,h=1000)
    vk.sheet("06_detalle",[dict(az=20,target=(0,0,1.4),dist=2.1,el=2),dict(az=150,target=(0,0,1.25),dist=2.4,el=8)],w=1000,h=1000)
ALL=[cuellos,pelo,capa,panuelo,pelo_fuera,nudo,katana,bolsa,foto]
