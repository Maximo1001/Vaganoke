
from pers_c import *
FIN={"index":[(.418,-.135,.850),(.420,-.153,.828),(.419,-.163,.805),(.419,-.170,.783)],"middle":[(.424,-.112,.845),(.433,-.128,.814),(.432,-.139,.788),(.432,-.147,.763)],"ring":[(.422,-.092,.842),(.431,-.099,.807),(.428,-.107,.782),(.427,-.116,.758)],"pinky":[(.418,-.068,.835),(.423,-.063,.805),(.423,-.063,.785),(.424,-.066,.763)],"thumb":[(.372,-.105,.897),(.367,-.150,.879),(.370,-.168,.864),(.372,-.180,.850)]}
BODY=[]; CLOTH=[]
JUEGO=vk.ROOT+r"\blender\protagonista_juego.blend"
def ctx():
    w=bpy.context.window_manager.windows[0]; ar=next(a for a in w.screen.areas if a.type=="VIEW_3D"); return dict(window=w,area=ar,region=next(r for r in ar.regions if r.type=="WINDOW"))
def solo(o,*extra):
    for x in bpy.context.view_layer.objects: x.select_set(False)
    for x in(o,*extra): x.hide_set(False); x.select_set(True)
    bpy.context.view_layer.objects.active=o
def abrir_juego():
    bpy.ops.wm.save_as_mainfile(filepath=JUEGO); bpy.data.collections["Colision"].hide_viewport=False
def aplicar():
    dg=bpy.context.evaluated_depsgraph_get()
    b=bpy.data.objects["CUERPO"]; b.modifiers[0].levels=1; b.modifiers[0].render_levels=1
    for cn in("Ropa","Espada","Base"):
        for o in list(bpy.data.collections[cn].objects):
            if o.type!="MESH": continue
            m=o.modifiers.get("Tinta"); 
            if m: o.modifiers.remove(m)
            m=o.modifiers.get("Grosor")
            if m: o.modifiers.remove(m) # en el juego la tela es de doble cara
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); dg.update()
    for cn in("Ropa","Espada","Base"):
        for o in list(bpy.data.collections[cn].objects):
            if o.type!="MESH": continue
            me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); M=o.matrix_world.copy(); o.modifiers.clear(); o.data=me; o.parent=None; me.transform(M); o.matrix_world.identity()
            i=me.materials.find("tinta")
            if i>=0: me.materials.pop(index=i)
            o.vertex_groups.clear()
def uvs():
    # sombrero: la cara de arriba lleva textura; el resto, color por vértice
    h=bpy.data.objects["SOMBRERO"]; n0=288*46; bm=bmesh.new(); bm.from_mesh(h.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.index>=n0],context="VERTS"); me=bpy.data.meshes.new("SOMBRERO_ARRIBA"); bm.to_mesh(me); bm.free(); me.materials.append(h.data.materials[0]); vk.kill("SOMBRERO_ARRIBA"); o=bpy.data.objects.new("SOMBRERO_ARRIBA",me); vk.put(o,"Ropa")
    bm=bmesh.new(); bm.from_mesh(h.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.index<n0],context="VERTS"); bm.to_mesh(h.data); bm.free()
    def put(o,uv):
        me=o.data; [me.uv_layers.remove(l) for l in list(me.uv_layers)]; L=me.uv_layers.new(name="UV"); li=np.empty(len(me.loops),dtype=np.int32); me.loops.foreach_get("vertex_index",li); L.data.foreach_set("uv",np.asarray(uv,dtype="f")[li].ravel())
    nu,nv=288,46; j,i=np.divmod(np.arange(nu*nv),nu); r=j/(nv-1); t=2*math.pi*i/nu; put(o,np.c_[.84+.155*r*np.sin(t),.16+.155*r*np.cos(t)])
    f=bpy.data.objects["FALDON"]; a=cos(f.data); s=[]
    # el faldón va subdividido: ángulo desplegado con ayuda del orden original
    src=f.data; nu,nv=150,30; kd=KDTree(nu*nv); 
    for k in range(nu*nv): kd.insert(a[k],k)
    kd.balance(); e=edges(src); uv=np.full((len(a),2),np.nan); j,i=np.divmod(np.arange(nu*nv),nu); uv[:nu*nv]=np.c_[i/(nu-1),1-j/(nv-1)]
    for _ in range(3):
        bad=np.isnan(uv[:,0])
        if not bad.any(): break
        S=np.zeros((len(a),2));C=np.zeros(len(a))
        for x,y in((0,1),(1,0)):
            ok=~np.isnan(uv[e[:,y],0]); np.add.at(S,e[ok,x],uv[e[ok,y]]); np.add.at(C,e[ok,x],1)
        g=bad&(C>0); uv[g]=S[g]/C[g][:,None]
    put(f,np.c_[.004+.992*uv[:,0],.335+.150*uv[:,1]])
    c=bpy.data.objects["CAPA"]; nu,nv=200,46; j,i=np.divmod(np.arange(len(c.data.vertices)),nu); put(c,np.c_[.004+.665*i/(nu-1),.004+.32*(1-j/(nv-1))])
    t=bpy.data.objects["TUNICA"]; me=t.data; a=cos(me); p=a.copy(); p[:,0]=abs(p[:,0]); ab,ac,at=near(p,ARM); w=ss(.15,.21,p[:,0]); mid=(-.02)*(1-w)+ac[:,1]*w; front=a[:,1]<mid
    fc=np.array([sum(front[v] for v in q.vertices)*2>len(q.vertices) for q in me.polygons]); ek={}
    for q in me.polygons:
        for k in q.edge_keys: ek.setdefault(k,[]).append(fc[q.index])
    for ed in me.edges: v=ek.get(tuple(sorted(ed.vertices)),[]); ed.use_seam=bool(len(v)==2 and v[0]!=v[1])
    solo(t)
    with bpy.context.temp_override(**ctx()):
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); [None for _ in(0,)]
        if not me.uv_layers: bpy.ops.mesh.uv_texture_add()
        bpy.ops.uv.unwrap(method="ANGLE_BASED",margin=.004); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.004); bpy.ops.object.mode_set(mode="OBJECT")
    me=t.data; L=me.uv_layers[0]; L.name="UV"; u=np.empty(len(me.loops)*2,dtype="f"); L.data.foreach_get("uv",u); u=u.reshape(-1,2); u=(u-u.min(0)); sc=min(.992/u[:,0].max(),.500/u[:,1].max()); u=u*sc+[.004,.494]; L.data.foreach_set("uv",u.ravel()); return "tunica %s"%(u.max(0),)
TEX=["TUNICA","FALDON","CAPA","SOMBRERO_ARRIBA"]
def objs(): return [o for cn in("Ropa","Espada","Base") for o in bpy.data.collections[cn].objects if o.type=="MESH"]
def hornear():
    sc=bpy.context.scene; eng=sc.render.engine; sc.render.engine="CYCLES"; sc.cycles.samples=8; sc.cycles.use_denoising=False
    try:
        pr=bpy.context.preferences.addons["cycles"].preferences
        for t in("OPTIX","CUDA"):
            try: pr.compute_device_type=t; pr.get_devices(); [setattr(d,"use",True) for d in pr.devices]; sc.cycles.device="GPU"; break
            except Exception: pass
    except Exception: pass
    im=bpy.data.images.get("telas") or bpy.data.images.new("telas",4096,4096); mats=[m for m in bpy.data.materials if m.use_nodes and m.node_tree.nodes.get("ALB")]
    for m in mats:
        T=m.node_tree; ou=next(n for n in T.nodes if n.type=="OUTPUT_MATERIAL"); T.links.new(T.nodes["ALB"].outputs[0],ou.inputs[0]); n=T.nodes.get("IMG") or T.nodes.new("ShaderNodeTexImage"); n.name="IMG"; n.image=im; T.nodes.active=n
    bpy.data.collections["Colision"].hide_render=True
    try:
        tx=[bpy.data.objects[n] for n in TEX]; solo(tx[0],*tx[1:])
        with bpy.context.temp_override(**ctx()): bpy.ops.object.bake(type="EMIT",target="IMAGE_TEXTURES",margin=12,use_clear=True)
        rest=[o for o in objs() if o.name not in TEX]
        for o in rest:
            c=o.data.color_attributes; 
            for x in list(c): c.remove(x)
            c.active_color=c.new("Col","FLOAT_COLOR","POINT")
        solo(rest[0],*rest[1:])
        with bpy.context.temp_override(**ctx()): bpy.ops.object.bake(type="EMIT",target="VERTEX_COLORS")
    finally:
        sc.render.engine=eng
    im.filepath_raw=vk.ROOT+r"\export\telas.png"; im.file_format="PNG"; im.save(); return "ok"
def aligerar():
    R_={"TUNICA":.24,"PANTALON":.22,"FALDON":.20,"CAPA":.45,"PANUELO":.18,"SOMBRERO":.17,"SOMBRERO_ARRIBA":.32,"PELO":.42,"SANDALIAS":.27,"PUNO":.32,"VAINA":.36,"VENDAS_PIERNA":.45,"VENDAS_BRAZO":.45,"FAJIN":.35,"CORDONES":.35,"LAZO":.4,"BOLSA":.45,"CUELLO":.6,"CUELLO_INT":.5,"REMATE":.4}
    b=bpy.data.objects["CUERPO"]; a=cos(b.data); x=np.abs(a[:,0]); hand=(x>.33)&(a[:,2]<.96); head=(a[:,2]>1.42)&(x<.12); chest=(a[:,2]>1.20)&(x<.09)&(a[:,1]<-.03); foot=a[:,2]<.17; keep=hand|head|chest|foot
    bm=bmesh.new(); bm.from_mesh(b.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not keep[v.index]],context="VERTS"); bm.to_mesh(b.data); bm.free(); R_["CUERPO"]=.22
    t={}
    for o in objs():
        r=R_.get(o.name)
        if r:
            m=o.modifiers.new("D","DECIMATE"); m.ratio=r; m.use_collapse_triangulate=True; bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); o.modifiers.clear(); o.data=me; shade(o)
        t[o.name]=sum(len(p.vertices)-2 for p in o.data.polygons)
    return dict(t,TOTAL=sum(t.values()))
def huesos():
    vk.kill("ESQUELETO"); ar=bpy.data.armatures.new("ESQUELETO"); o=bpy.data.objects.new("ESQUELETO",ar); vk.put(o,"Esqueleto"); solo(o); BODY.clear(); CLOTH.clear()
    A=center(ARM,.0,1.97,20,.085); L=center(LEG,.05,1.97,20,.12)
    with bpy.context.temp_override(**ctx()):
        bpy.ops.object.mode_set(mode="EDIT"); E=ar.edit_bones
        def b(n,h,t,p=None,con=False,cl=False,df=True):
            x=E.new(n); x.head=h; x.tail=t
            if p: x.parent=E[p]; x.use_connect=con
            x.use_deform=df; (CLOTH if cl else BODY).append(n) if df else None; return x
        b("root",(0,0,0),(0,.15,0),df=False); b("hips",(0,-.01,.96),(0,-.012,1.06),"root"); b("spine",(0,-.012,1.06),(0,-.015,1.19),"hips",True); b("chest",(0,-.015,1.19),(0,.005,1.40),"spine",True); b("neck",(0,.005,1.42),(0,-.025,1.52),"chest"); b("head",(0,-.025,1.52),(0,-.03,1.74),"neck",True)
        for s,S in((1,"L"),(-1,"R")):
            m=lambda p:(p[0]*s,p[1],p[2])
            b("shoulder."+S,m((.02,-.02,1.405)),m((.145,.005,1.395)),"chest"); b("upperarm."+S,m((.155,.005,1.375)),m(ARM[1]),"shoulder."+S); b("forearm."+S,m(ARM[1]),m((.365,-.075,.915)),"upperarm."+S,True); b("hand."+S,m((.365,-.075,.915)),m((.418,-.100,.850)),"forearm."+S,True)
            for f,P in FIN.items():
                for i in range(3): b("%s%d.%s"%(f,i+1,S),m(P[i]),m(P[i+1]),("%s%d.%s"%(f,i,S)) if i else "hand."+S,i>0)
            b("thigh."+S,m((.088,-.02,.90)),m((.135,-.004,.495)),"hips"); b("shin."+S,m((.135,-.004,.495)),m((.170,.060,.095)),"thigh."+S,True); b("foot."+S,m((.170,.060,.095)),m((.205,-.035,.025)),"shin."+S,True); b("toe."+S,m((.205,-.035,.025)),m((.222,-.085,.018)),"foot."+S,True)
            b("socket."+S,m((.400,-.115,.850)),m((.400,-.215,.850)),"hand."+S,df=False)
            b("manga."+S,m((.262,.055,1.13)),m((.285,.060,.985)),"forearm."+S,cl=True)
            t=[(.082,-.075,1.56),(.088,-.110,1.46),(.092,-.130,1.37),(.092,-.140,1.27)]
            for i in range(3): b("mechon%d.%s"%(i+1,S),m(t[i]),m(t[i+1]),"mechon%d.%s"%(i,S) if i else "head",i>0,True)
        for k in range(8):
            a=k*math.pi/4; P=lambda r,q,z:(r*math.sin(a),-.028+q*math.cos(a),z); b("falda%d_1"%k,P(.158,.118,1.05),P(.205,.160,.89),"hips",cl=True); b("falda%d_2"%k,P(.205,.160,.89),P(.250,.205,.70),"falda%d_1"%k,True,True)
        for k,a in enumerate((-80,-40,0,40,80)):
            a=R(a); P=lambda r,q,z:(r*math.sin(a),q*math.cos(a),z); b("capa%d_1"%k,P(.17,.12,1.37),P(.21,.145,1.25),"chest",cl=True); b("capa%d_2"%k,P(.21,.145,1.25),P(.24,.16,1.11),"capa%d_1"%k,True,True)
        T=[(0,.085,1.505),(.012,.125,1.42),(.020,.148,1.32),(.028,.158,1.21),(.034,.165,1.10),(.036,.168,.99)]
        for i in range(5): b("coleta%d"%(i+1),T[i],T[i+1],"coleta%d"%i if i else "head",i>0,True)
        T=catmull([(.10,.075,1.492),(.13,.125,1.47),(.16,.20,1.41),(.20,.29,1.335),(.23,.43,1.27),(.28,.57,1.235)],7)
        for i in range(6): b("panuelo%d"%(i+1),T[i],T[i+1],"panuelo%d"%i if i else "chest",i>0,True)
        T=[(-.08,-.160,1.095),(-.095,-.185,.97),(-.105,-.200,.85),(-.11,-.21,.73)]
        for i in range(3): b("nudo%d"%(i+1),T[i],T[i+1],"nudo%d"%i if i else "hips",i>0,True)
        b("bolsa",(-.205,.09,1.08),(-.205,.10,.93),"hips",cl=True); b("vaina",(.165,-.150,1.118),(.20,.18,1.0),"hips",cl=True); b("arma",(.165,-.150,1.118),(.156,-.05,1.079),"vaina",cl=True)
        bpy.ops.object.mode_set(mode="OBJECT")
    o.show_in_front=True; ar.display_type="STICK"; return "%d huesos"%len(ar.bones)
def pesos():
    sk=bpy.data.objects["ESQUELETO"]; me=bodylvl0(); t=bpy.data.objects.new("_piel",me); vk.put(t,"Esqueleto")
    for n in CLOTH: sk.data.bones[n].use_deform=False
    solo(t,sk); bpy.context.view_layer.objects.active=sk
    with bpy.context.temp_override(**ctx()): bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    for n in CLOTH: sk.data.bones[n].use_deform=True
    ALLB=BODY+CLOTH; ix={n:i for i,n in enumerate(ALLB)}; W=np.zeros((len(me.vertices),len(ALLB))); g={x.index:x.name for x in t.vertex_groups}
    for v in me.vertices:
        for q in v.groups:
            if g[q.group] in ix: W[v.index,ix[g[q.group]]]=q.weight
    zero=int((W.sum(1)<.01).sum()); B=cos(me); bpy.data.objects.remove(t); good=W.sum(1)>.01; W=W[good]; B=B[good]; W/=W.sum(1,keepdims=True)
    trunk=np.abs(B[:,0])<.165
    def tree(mask):
        ids=np.nonzero(mask)[0]; kd=KDTree(len(ids)); [kd.insert(B[i],k) for k,i in enumerate(ids)]; kd.balance(); return kd,ids
    full=tree(np.ones(len(B),bool)); arm=tree(~trunk&(B[:,2]>.74)); leg=(tree(B[:,2]<1.12))
    def copy_(a,T,n=6):
        kd,ids=T; O=np.zeros((len(a),len(ALLB)))
        for i,p in enumerate(a):
            q=kd.find_n(p,n); w=np.array([1/(d+.002)**2 for _,_,d in q]); O[i]=(W[[ids[k] for _,k,_ in q]]*w[:,None]).sum(0)/w.sum()
        return O
    def sm(O,me,n):
        e=edges(me); d=np.bincount(e.ravel(),minlength=len(O)).astype(float); d[d==0]=1
        for _ in range(n):
            s=np.zeros_like(O); np.add.at(s,e[:,0],O[e[:,1]]); np.add.at(s,e[:,1],O[e[:,0]]); O=O*.5+s/d[:,None]*.5
        return O
    def chain(O,a,names,val,k):
        """reparte k entre los huesos de la cadena según val (0..n)"""
        n=len(names); O*=(1-k)[:,None]
        for i,nm in enumerate(names):
            O[:,ix[nm]]+=k*np.clip(1-np.abs(np.clip(val,.5,n-.5)-(i+.5)),0,1)
        return O
    one=lambda a,n:np.eye(len(ALLB))[[ix[n]]*len(a)]
    for o in objs():
        a=cos(o.data); n=o.name; x,y,z=a.T
        if n in("SOMBRERO","SOMBRERO_ARRIBA","REMATE"): O=one(a,"head")
        elif n in("PUNO","HOJA"): O=one(a,"arma")
        elif n=="VAINA": O=one(a,"vaina")
        elif n=="BOLSA":
            O=copy_(a,full); k=((x<-.13)&(z<1.075)&(y>-.05)).astype(float); O=O*(1-k)[:,None]+one(a,"bolsa")*k[:,None]; O=sm(O,o.data,1)
        elif n=="FAJIN": O=one(a,"hips")*.55+one(a,"spine")*.45
        elif n=="NUDO": O=chain(one(a,"hips"),a,["nudo1","nudo2","nudo3"],(1.09-z)/.12,ss(1.085,1.05,z))
        elif n in("PELO","LAZO"):
            O=one(a,"head"); back=(y>.06)&(z<1.52); O=chain(O,a,["coleta%d"%i for i in range(1,6)],(1.505-z)/.103,np.where(back,ss(1.515,1.47,z),0))
            for s,S in((1,"L"),(-1,"R")): O=chain(O,a,["mechon%d.%s"%(i,S) for i in(1,2,3)],(1.56-z)/.097,np.where((~back)&(x*s>.03)&(y<.06),ss(1.575,1.53,z),0))
        elif n=="PANUELO":
            O=copy_(a,tree(np.abs(B[:,0])<.10)); O=one(a,"chest")*.6+one(a,"neck")*.4; bn=sk.data.bones; P=np.array([bn["panuelo%d"%i].head_local[:] for i in range(1,7)]+[bn["panuelo6"].tail_local[:]]); d,c,t=near(a,P); tail=((y>.095)&(x>.04))|(y>.14); O=chain(O,a,["panuelo%d"%i for i in range(1,7)],t,np.where(tail,ss(.0,.5,t),0))
        elif n=="FALDON":
            O=one(a,"hips"); th=np.arctan2(x,y+.028)%(2*math.pi)/(math.pi/4); k=ss(1.06,1.0,z); v=(1.05-z)/.17
            C=np.zeros_like(O)
            for q in range(8):
                f=np.clip(1-np.abs((th-q+4)%8-4),0,1); C[:,ix["falda%d_1"%q]]+=f*np.clip(1.5-np.clip(v,.5,1.5),0,1); C[:,ix["falda%d_2"%q]]+=f*np.clip(np.clip(v,.5,1.5)-.5,0,1)
            O=O*(1-k)[:,None]+C*k[:,None]
        elif n=="CAPA":
            O=sm(copy_(a,full,8),o.data,14); th=np.degrees(np.arctan2(x,y))/40+2; k=ss(1.36,1.22,z)*ss(2.6,1.7,np.abs(th-2))*.9; C=np.zeros_like(O); v=(1.37-z)/.13
            for q in range(5):
                f=np.clip(1-np.abs(np.clip(th,0,4)-q),0,1); C[:,ix["capa%d_1"%q]]+=f*np.clip(1.5-np.clip(v,.5,1.5),0,1); C[:,ix["capa%d_2"%q]]+=f*np.clip(np.clip(v,.5,1.5)-.5,0,1)
            O=O*(1-k)[:,None]+C*k[:,None]
        elif n=="TUNICA":
            O=copy_(a,full); s=(np.abs(x)>.205); O[s]=copy_(a[s],arm); O=sm(O,o.data,6); g=manga_k(o.data,a); p=a.copy(); p[:,0]=abs(p[:,0]); _,_,at=near(p,ARM); fo=ss(.72,1.12,at); k=1-ss(.17,.29,g); AW=np.zeros_like(O)
            for q,S in((1,"L"),(-1,"R")): m=(x*q>0); AW[m,ix["upperarm."+S]]=(1-fo)[m]; AW[m,ix["forearm."+S]]=fo[m]
            O=O*(1-k)[:,None]+AW*k[:,None]; O=sm(O,o.data,3)
            for q,S in((1,"L"),(-1,"R")):
                p=a.copy(); p[:,0]=abs(p[:,0]); ab,ac,at=near(p,ARM); k=np.where(x*q>.2,ss(.055,.12,ac[:,2]-z)*ss(.55,.95,at)*.8,0); O=O*(1-k)[:,None]+one(a,"manga."+S)*k[:,None]
        elif n=="PANTALON": O=sm(copy_(a,leg),o.data,8)
        else: O=copy_(a,full,4)
        if n in("SANDALIAS",): O=sm(O,o.data,4)
        # como mucho 4 huesos por vértice
        m=np.argsort(-O,1)[:,4:]; np.put_along_axis(O,m,0,1); O/=np.maximum(O.sum(1,keepdims=True),1e-6)
        o.vertex_groups.clear()
        for i,nm in enumerate(ALLB):
            v=np.nonzero(O[:,i]>.004)[0]
            if len(v):
                G=o.vertex_groups.new(name=nm)
                for j in v: G.add([int(j)],float(O[j,i]),"REPLACE")
        o.modifiers.clear(); md=o.modifiers.new("Esqueleto","ARMATURE"); md.object=sk; o.parent=sk
    return "sin peso en piel: %d"%zero
def bodylvl0():
    # se guardó una copia sin subdividir antes de recortar
    return bpy.data.meshes["PIEL0"].copy()
def guardar_piel():
    o=bpy.data.objects["CUERPO"]; [o.modifiers.remove(x) for x in list(o.modifiers) if x.name in("Tinta","Grosor")]; m=o.modifiers[0]; k=m.levels; m.levels=0; dg=bpy.context.evaluated_depsgraph_get(); dg.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.name="PIEL0"; me.use_fake_user=True; m.levels=k; return len(me.vertices)

def exportar():
    sk=bpy.data.objects["ESQUELETO"]; im=bpy.data.images["telas"]
    def flat(n,tex):
        m=bpy.data.materials.get(n) or bpy.data.materials.new(n); m.use_nodes=True; T=m.node_tree; T.nodes.clear(); b=T.nodes.new("ShaderNodeBsdfPrincipled"); o=T.nodes.new("ShaderNodeOutputMaterial"); T.links.new(b.outputs[0],o.inputs[0]); b.inputs["Roughness"].default_value=1
        if tex: i=T.nodes.new("ShaderNodeTexImage"); i.image=im; T.links.new(i.outputs[0],b.inputs["Base Color"])
        else: c=T.nodes.new("ShaderNodeVertexColor"); c.layer_name="Col"; T.links.new(c.outputs[0],b.inputs["Base Color"])
        m.use_backface_culling=False; return m
    mt,mc=flat("telas",True),flat("color",False); cp=[]
    vk.kill("PROTA")
    for o in objs():
        c=o.copy(); c.data=o.data.copy(); vk.put(c,"Export"); me=c.data; t=o.name in TEX; me.materials.clear(); me.materials.append(mt if t else mc); me.polygons.foreach_set("material_index",[0]*len(me.polygons))
        for a in list(me.attributes):
            if a.name in("borde","arco"): me.attributes.remove(a)
        if t:
            for x in list(me.color_attributes): me.color_attributes.remove(x)
            k=me.color_attributes.new("Col","FLOAT_COLOR","POINT"); k.data.foreach_set("color",[1.0]*len(k.data)*4); me.color_attributes.active_color=k
        if not t: [me.uv_layers.remove(l) for l in list(me.uv_layers)]; me.uv_layers.new(name="UV")
        else: [me.uv_layers.remove(l) for l in [x for x in me.uv_layers if x.name!="UV"]]
        cp.append(c)
    j=join("PROTA",cp,"Export"); j.data.name="PROTA"; solo(j,sk); f=vk.ROOT+r"\\export\\protagonista.glb"
    with bpy.context.temp_override(**ctx()):
        bpy.ops.export_scene.gltf(filepath=f,use_selection=True,export_format="GLB",export_image_format="JPEG",export_image_quality=90,export_vertex_color="ACTIVE",export_animations=False,export_skins=True,export_def_bones=False,export_yup=True,export_apply=False)
    bpy.data.collections["Export"].hide_viewport=True; bpy.data.collections["Export"].hide_render=True; return "%d KB"%(os.path.getsize(f)//1024)
import os

def manga_k(me,a):
    """distancia por la tela desde el puño: distingue manga de torso aunque se toquen"""
    import heapq
    b=boundary(me)&(np.abs(a[:,0])>.25); e=edges(me); nb=[[] for _ in a]; L=np.linalg.norm(a[e[:,0]]-a[e[:,1]],axis=1)
    for (x,y),l in zip(e,L): nb[x].append((y,l)); nb[y].append((x,l))
    D=np.full(len(a),9.0); h=[(0.0,int(i)) for i in np.nonzero(b)[0]]; D[b]=0
    while h:
        d,i=heapq.heappop(h)
        if d>D[i]: continue
        for j,l in nb[i]:
            if d+l<D[j]: D[j]=d+l; heapq.heappush(h,(d+l,int(j)))
    return D
