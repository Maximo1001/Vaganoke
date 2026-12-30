
from pers_b import *
from mathutils.kdtree import KDTree
def bordes(name,sub=None):
    """distancia al borde y posición a lo largo de él, para pintar ribetes y costuras"""
    o=bpy.data.objects[name]; me=o.data; a=cos(me); e=edges(me); l=np.empty(len(me.loops),dtype=np.int32); me.loops.foreach_get("edge_index",l); be=e[np.bincount(l,minlength=len(e))==1]; nb={}
    for x,y in be: nb.setdefault(int(x),[]).append(int(y)); nb.setdefault(int(y),[]).append(int(x))
    arc={}
    for s in nb:
        if s in arc: continue
        arc[s]=0.0; st=[s]
        while st:
            x=st.pop()
            for y in nb[x]:
                if y not in arc: arc[y]=arc[x]+float(np.linalg.norm(a[x]-a[y])); st.append(y)
    ids=[i for i in arc if sub is None or sub(a[i])]; kd=KDTree(len(ids))
    for k,i in enumerate(ids): kd.insert(a[i],k)
    kd.balance(); D=np.zeros(len(a)); A=np.zeros(len(a))
    for i,p in enumerate(a): _,k,d=kd.find(p); D[i]=d; A[i]=arc[ids[k]]
    for n,v in(("borde",D),("arco",A)):
        t=me.attributes.get(n) or me.attributes.new(n,"FLOAT","POINT"); t.data.foreach_set("value",v.astype("f"))
def pintar(name,rgb,shade=(0.60,0.50,0.62),deep=(0.36,0.29,0.46),light=(1.10,1.07,0.98),cut=(0.16,0.47),brush=0.10,var=0.10,scale=9,streak=(1,1,1),trim=None,motif=None,dust=None,spec=0,face=False,weave=0.0,mascaras=(),aodist=.05,esc=1.0):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes=True; T=m.node_tree; N=T.nodes; N.clear(); K=T.links.new
    def n(t,**k):
        x=N.new(t)
        for a,b in k.items(): setattr(x,a,b)
        return x
    def val(x):
        return x
    def math_(op,a,b=None,c=None):
        x=n("ShaderNodeMath",operation=op)
        for i,v in enumerate((a,b,c)):
            if v is None: continue
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            else: K(v,x.inputs[i])
        return x.outputs[0]
    def mix(f,a,b,mode="MIX"):
        x=n("ShaderNodeMix",data_type="RGBA",blend_type=mode); 
        for i,v in((0,f),(6,a),(7,b)):
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            elif isinstance(v,tuple): x.inputs[i].default_value=(*v,1)
            else: K(v,x.inputs[i])
        return x.outputs[2]
    lin=lambda c:tuple(max(v,0)**2.2 for v in c)
    tc=n("ShaderNodeTexCoord").outputs["Object"]
    def noi(sc,det=3,st=(1,1,1),dist=0.0):
        mp=n("ShaderNodeMapping"); mp.inputs["Scale"].default_value=st; K(tc,mp.inputs[0]); x=n("ShaderNodeTexNoise"); x.inputs["Scale"].default_value=sc; x.inputs["Detail"].default_value=det; x.inputs["Distortion"].default_value=dist; K(mp.outputs[0],x.inputs["Vector"]); return x.outputs[0]
    big=noi(scale*.35,2); mid=noi(scale*2.2,4,streak,.6); fine=noi(scale*9,2,streak)
    base=mix(1.0,lin(rgb),lin(rgb))
    v=math_("MULTIPLY_ADD",math_("SUBTRACT",big,.5),var*2.4,1.0); v=math_("ADD",v,math_("MULTIPLY",math_("SUBTRACT",mid,.5),var*1.6)); v=math_("ADD",v,math_("MULTIPLY",math_("SUBTRACT",fine,.5),var*.8))
    def hsv_(f):
        cb=n("ShaderNodeCombineColor"); [K(f,cb.inputs[i]) for i in range(3)]; return cb.outputs[0]
    hs=n("ShaderNodeHueSaturation"); K(base,hs.inputs["Color"]); K(v,hs.inputs["Value"]); K(math_("MULTIPLY_ADD",math_("SUBTRACT",mid,.5),.03,.5),hs.inputs["Hue"]); col_=hs.outputs[0]
    for at_,mc_ in mascaras: col_=mix(n("ShaderNodeAttribute",attribute_name=at_).outputs["Fac"],col_,mix(1.0,tuple(lin(mc_)),hsv_(v),"MULTIPLY"))
    if trim:
        bd=n("ShaderNodeAttribute",attribute_name="borde").outputs["Fac"]; ar=n("ShaderNodeAttribute",attribute_name="arco").outputs["Fac"]; wb=math_("ADD",bd,math_("MULTIPLY",math_("SUBTRACT",mid,.5),.0025)); w,tc_=trim
        col_=mix(math_("LESS_THAN",wb,w),col_,tuple(lin(tc_)))
        d1=math_("LESS_THAN",math_("ABSOLUTE",math_("SUBTRACT",bd,w*.72)),.0009); d1=math_("MULTIPLY",d1,math_("GREATER_THAN",math_("SINE",math_("MULTIPLY",ar,620/esc)),-.2)); col_=mix(d1,col_,tuple(lin((.96,.90,.72))))
        if motif:
            c0,amp,k,mc=motif # ondas de viento: tres trazos que se abren y cierran
            for q,(o,th) in enumerate(((0,.0021*esc),(.010*esc,.0014*esc),(.018*esc,.0009*esc))):
                wv=math_("MULTIPLY",math_("SINE",math_("ADD",math_("MULTIPLY",ar,k),q*.55)),amp); dd=math_("ABSOLUTE",math_("SUBTRACT",bd,math_("ADD",wv,c0+o))); tt=math_("MULTIPLY",math_("ADD",math_("SINE",math_("ADD",math_("MULTIPLY",ar,k*.5),q)),1.25),th*.75); col_=mix(math_("LESS_THAN",dd,tt),col_,tuple(lin(mc)))
    if dust:
        z=n("ShaderNodeSeparateXYZ"); K(tc,z.inputs[0]); z0,z1,dc=dust; r=n("ShaderNodeMapRange",clamp=True); K(math_("ADD",z.outputs[2],math_("MULTIPLY",math_("SUBTRACT",mid,.5),.22)),r.inputs[0]); r.inputs[1].default_value=z1; r.inputs[2].default_value=z0; col_=mix(math_("MULTIPLY",r.outputs[0],.55),col_,tuple(lin(dc)))
    df=n("ShaderNodeBsdfDiffuse"); df.inputs[0].default_value=(1,1,1,1); s2=n("ShaderNodeShaderToRGB"); K(df.outputs[0],s2.inputs[0]); bw=n("ShaderNodeRGBToBW"); K(s2.outputs[0],bw.inputs[0])
    li=math_("ADD",bw.outputs[0],math_("MULTIPLY",math_("SUBTRACT",mid,.5),brush*1.6)); li=math_("ADD",li,math_("MULTIPLY",math_("SUBTRACT",fine,.5),brush*.6))
    def step_(a,soft=.022):
        r=n("ShaderNodeMapRange",clamp=True,interpolation_type="SMOOTHSTEP"); K(li,r.inputs[0]); r.inputs[1].default_value=a-soft; r.inputs[2].default_value=a+soft; return r.outputs[0]
    ao=n("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value=aodist; ao.samples=8; aob=n("ShaderNodeMapRange",clamp=True,interpolation_type="SMOOTHSTEP"); K(math_("ADD",ao.outputs["AO"],math_("MULTIPLY",math_("SUBTRACT",mid,.5),.25)),aob.inputs[0]); aob.inputs[1].default_value=.38; aob.inputs[2].default_value=.52
    ge=n("ShaderNodeNewGeometry"); dt=n("ShaderNodeVectorMath",operation="DOT_PRODUCT"); K(ge.outputs["Normal"],dt.inputs[0]); dt.inputs[1].default_value=(-.52,-.50,.69)
    f2=math_("ADD",dt.outputs["Value"],math_("MULTIPLY",math_("SUBTRACT",mid,.5),brush*3)); r2=n("ShaderNodeMapRange",clamp=True,interpolation_type="SMOOTHSTEP"); K(f2,r2.inputs[0]); r2.inputs[1].default_value=.02; r2.inputs[2].default_value=.16
    r3=n("ShaderNodeMapRange",clamp=True,interpolation_type="SMOOTHSTEP"); K(f2,r3.inputs[0]); r3.inputs[1].default_value=.50; r3.inputs[2].default_value=.60
    low=tuple(x*y for x,y in zip(shade,(.70,.66,.76))); hi=tuple(x*1.14 for x in shade); shd=mix(r3.outputs[0],mix(r2.outputs[0],low,tuple(shade)),hi); sh=mix(aob.outputs[0],tuple(deep),shd); lit=sh; lit=mix(step_(cut[1]),lit,(1.0,1.0,1.0)); lit=mix(step_(cut[1]+.42,.03),lit,tuple(light)); occ=mix(aob.outputs[0],(.72,.64,.70),(1.0,1.0,1.0)); lit=mix(1.0,lit,occ,"MULTIPLY")
    c=mix(1.0,col_,lit,"MULTIPLY")
    fr=n("ShaderNodeFresnel"); fr.inputs[0].default_value=1.22; rim=math_("MULTIPLY",math_("GREATER_THAN",math_("ADD",fr.outputs[0],math_("MULTIPLY",math_("SUBTRACT",mid,.5),.12)),.30),math_("MULTIPLY",step_(cut[1]),.35)); c=mix(rim,c,tuple(min(1,x*1.35+.06) for x in lin(rgb)))
    if spec:
        g=n("ShaderNodeBsdfGlossy"); g.inputs[0].default_value=(1,1,1,1); g.inputs["Roughness"].default_value=.28; s3=n("ShaderNodeShaderToRGB"); K(g.outputs[0],s3.inputs[0]); b3=n("ShaderNodeRGBToBW"); K(s3.outputs[0],b3.inputs[0]); c=mix(math_("MULTIPLY",math_("GREATER_THAN",math_("ADD",b3.outputs[0],math_("MULTIPLY",math_("SUBTRACT",mid,.5),.3)),.62),spec),c,tuple(min(1,x*1.6+.25) for x in lin(rgb)))
    if face:
        z=n("ShaderNodeSeparateXYZ"); K(tc,z.inputs[0]); r=n("ShaderNodeMapRange",clamp=True,interpolation_type="SMOOTHERSTEP"); K(math_("ADD",z.outputs[2],math_("MULTIPLY",z.outputs[1],-.10)),r.inputs[0]); r.inputs[1].default_value=1.455; r.inputs[2].default_value=1.585; c=mix(math_("MULTIPLY",r.outputs[0],.985),c,(.017,.010,.013))
    al=mix(1.0,col_,(1.0,1.0,1.0),"MULTIPLY")
    if name=="paja":
        gp=n("ShaderNodeNewGeometry"); pr=n("ShaderNodeMapRange",clamp=True); K(gp.outputs["Pointiness"],pr.inputs[0]); pr.inputs[1].default_value=.44; pr.inputs[2].default_value=.505; pr.inputs[3].default_value=.50; pr.inputs[4].default_value=1.04; cb=n("ShaderNodeCombineColor"); [K(pr.outputs[0],cb.inputs[i]) for i in range(3)]; al=mix(1.0,al,cb.outputs[0],"MULTIPLY")
    if face: al=mix(math_("MULTIPLY",r.outputs[0],.985),al,(.017,.010,.013))
    e2=n("ShaderNodeEmission"); e2.name="ALB"; K(al,e2.inputs[0])
    em=n("ShaderNodeEmission"); em.name="TOON"; K(c,em.inputs[0]); ou=n("ShaderNodeOutputMaterial"); K(em.outputs[0],ou.inputs[0]); m.diffuse_color=(*rgb,1); return m
def tinta():
    m=bpy.data.materials.get("tinta") or bpy.data.materials.new("tinta"); m.use_nodes=True; N=m.node_tree.nodes; N.clear(); e=N.new("ShaderNodeEmission"); e.inputs[0].default_value=(.012,.008,.010,1); o=N.new("ShaderNodeOutputMaterial"); m.node_tree.links.new(e.outputs[0],o.inputs[0]); m.use_backface_culling=True; m.use_backface_culling_shadow=True; return m
def contorno(o,th,solid=0.0):
    for n in("Grosor","Tinta"):
        if o.modifiers.get(n): o.modifiers.remove(o.modifiers[n])
    if solid: s=o.modifiers.new("Grosor","SOLIDIFY"); s.thickness=solid; s.offset=0
    t=tinta(); nm=len([x for x in o.data.materials if x and x.name!="tinta"])
    if "tinta" not in [x.name for x in o.data.materials if x]: o.data.materials.append(t)
    g=o.vertex_groups.get("trazo") or o.vertex_groups.new(name="trazo"); a=cos(o.data)
    for i,p in enumerate(a): g.add([i],.62+.75*max(-.5,min(.5,noise.noise(Vector(p)*11))),"REPLACE")
    s=o.modifiers.new("Tinta","SOLIDIFY"); s.thickness=th; s.offset=1; s.use_flip_normals=True; s.use_rim=False; s.material_offset=20; s.vertex_group="trazo"; s.use_quality_normals=True
def acabado():
    bordes("TUNICA",lambda p:abs(p[0])>.2); bordes("FALDON",lambda p:p[2]<1.05); bordes("CAPA",lambda p:p[2]<1.47); bordes("PANUELO") 
    B=(.46,.31,.20)
    pintar("tunica",(.95,.86,.60),trim=(.020,(.74,.56,.36)),motif=(.036,.0050,105,(.83,.68,.42)),var=.07,streak=(1,1,.25),dust=(.66,.80,(.78,.66,.46)))
    pintar("capa",(.74,.57,.39),trim=(.014,B),motif=(.034,.0065,82,(.95,.85,.58)),var=.12,streak=(1,1,.3))
    pintar("panuelo",(.95,.79,.42),var=.09,streak=(.5,.5,1)); pintar("pantalon",(.58,.43,.30),var=.12,streak=(1,1,.2),dust=(.34,.52,(.72,.60,.44)))
    pintar("crema",(.96,.92,.82),var=.05); pintar("marron",(.62,.44,.29),var=.10); pintar("oscuro",(.33,.22,.17),var=.16,cut=(.16,.42)); pintar("venda",(.90,.82,.67),var=.09,streak=(1,1,3),dust=(.08,.22,(.62,.50,.36)))
    pintar("paja",(.88,.74,.46),var=.13,scale=16); pintar("cuerda",(.56,.40,.26),var=.12,scale=20); pintar("cuerda_clara",(.93,.84,.60),var=.1,scale=20); pintar("pelo",(.56,.38,.235),var=.13,scale=14,streak=(1,1,.12),light=(1.22,1.16,1.0),cut=(.16,.40))
    pintar("bolsa",(.60,.43,.28),var=.14); pintar("capa_osc",(.46,.31,.21),var=.14); pintar("calabaza",(.82,.57,.29),var=.12,spec=.5); pintar("laca",(.20,.13,.11),var=.10,spec=.45); pintar("bronce",(.72,.55,.29),var=.14,spec=.8); pintar("acero",(.82,.86,.87),var=.05,spec=.9); pintar("trenza",(.38,.25,.17),var=.10); pintar("piel_raya",(.95,.91,.80),var=.06,scale=40)
    pintar("piel",(.93,.73,.58),shade=(.74,.52,.52),deep=(.50,.33,.40),var=.03,face=True,brush=.05)
    b=bpy.data.objects["CUERPO"]; b.data.materials.clear(); b.data.materials.append(bpy.data.materials["piel"])
    th={"PELO":.0016,"CORDONES":.0010,"SANDALIAS":.0012,"SOMBRERO":.0014,"KATANA":.0012,"PUNO":.0010,"VAINA":.0014,"HOJA":.0010,"LAZO":.0010,"VENDAS_PIERNA":.0013,"VENDAS_BRAZO":.0012,"CUELLO_INT":.0012}
    for o in list(bpy.data.collections["Ropa"].objects)+list(bpy.data.collections["Espada"].objects)+[b]:
        if o.type=="MESH": contorno(o,th.get(o.name,.0020),{"TUNICA":.003,"FALDON":.003,"CAPA":.0045,"PANUELO":.002,"NUDO":.002}.get(o.name,0))
    W=bpy.context.scene.world.node_tree.nodes["Background"]; W.inputs[0].default_value=(.40,.50,.44,1); W.inputs[1].default_value=.75
    S=bpy.data.objects["SOL"]; S.data.energy=2.6; S.rotation_euler=(.80,.10,-.62); bpy.data.objects["RELLENO"].data.energy=.25; bpy.context.scene.eevee.use_shadows=True
def guardar(): bpy.ops.wm.save_mainfile()
def foto():
    vk.sheet("08_completo",[dict(az=0),dict(az=38),dict(az=90),dict(az=180)],dist=4.6,target=(0,0,0.9),w=640,h=1000,samples=48)
def foto2():
    vk.sheet("08_detalle",[dict(az=20,target=(0,0,1.4),dist=2.1,el=2),dict(az=150,target=(0,0,1.25),dist=2.4,el=8)],w=1000,h=1000,samples=48)

def hoja():
    sc=bpy.context.scene; hid=[]
    for cn in("Ropa","Base"):
        c=bpy.data.collections[cn]; hid.append((c,c.hide_render)); c.hide_render=True
    e=bpy.data.objects["ESPADA_CTRL"]; M=e.matrix_world.copy(); from mathutils import Matrix; e.matrix_world=Matrix.Rotation(math.pi,4,'X'); v=bpy.data.objects["VAINA"]; L=v.location.copy(); v.location=(.02,0,.10); bpy.context.view_layer.update()
    try: vk.shot("08_katana",az=0,el=0,dist=2.2,target=(.25,0,-.03),lens=62,w=1600,h=700,samples=48)
    finally:
        e.matrix_world=M; v.location=L
        for c,h in hid: c.hide_render=h
def medidas():
    dg=bpy.context.evaluated_depsgraph_get(); t={}
    for cn in("Ropa","Espada","Base"):
        for o in bpy.data.collections[cn].objects:
            if o.type=="MESH": t[o.name]=sum(len(p.vertices)-2 for p in o.data.polygons)
    return dict(t,TOTAL=sum(t.values()))
def vista():
    for w in bpy.context.window_manager.windows:
        for ar in w.screen.areas:
            if ar.type=="VIEW_3D":
                sp=ar.spaces.active; sp.shading.type="RENDERED"; sp.overlay.show_overlays=False; sp.region_3d.view_location=(0,0,.92); sp.region_3d.view_distance=3.4; from mathutils import Euler; sp.region_3d.view_rotation=Euler((math.radians(86),0,math.radians(32))).to_quaternion(); sp.region_3d.view_perspective="PERSP"
    bpy.data.collections["Colision"].hide_viewport=True

def cuello_dentro():
    o=bpy.data.objects["CUELLO_INT"]; a=cos(o.data); k=ss(1.455,1.485,a[:,2])[:,None]; c=np.array([0,-.012,0]); b=a.copy(); b[:,:2]=c[:2]+(a[:,:2]-c[:2])*.90; b[:,2]-=.022; setcos(o.data,a*(1-k)+b*k)

def capa_cuello():
    o=bpy.data.objects["CAPA"]; a=cos(o.data); k=ss(1.462,1.492,a[:,2])*ss(.03,-.04,a[:,1]); a[:,0]*=1-.22*k; a[:,1]=-.02+(a[:,1]+.02)*(1-.30*k); a[:,2]-=.030*k; setcos(o.data,a)
