"""La grulla: pasa las mallas a Blender, arma el esqueleto, hornea animaciones y exporta. Uso: python grulla_b.py [rapido] """
import os, sys, math, numpy as np
os.environ.setdefault("VAGANOKE", os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy; from mathutils import Matrix, Vector, Quaternion
import grulla_a as G
R=os.environ["VAGANOKE"]
def malla(n,M,sk,mat):
    V,F,C,L,U,W=M.junta(); me=bpy.data.meshes.new("X_"+n); me.vertices.add(len(V)); me.vertices.foreach_set("co",V.astype("f").ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index",F.astype("i").ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start",np.arange(0,F.size,3,dtype="i")); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth",[True]*len(F)); me.materials.append(mat)
    c=me.color_attributes.new("Col","FLOAT_COLOR","POINT"); c.data.foreach_set("color",np.c_[np.clip(C,0,1),np.ones(len(V))].astype("f").ravel()); c=me.color_attributes.new("_LIBRE","FLOAT_COLOR","POINT"); c.data.foreach_set("color",np.clip(L,0,1).astype("f").ravel()); me.color_attributes.active_color=me.color_attributes["Col"]; u=me.uv_layers.new(name="UV"); u.data.foreach_set("uv",U[F.ravel()].astype("f").ravel()); me.validate()
    o=bpy.data.objects.new("X_"+n,me); bpy.context.scene.collection.objects.link(o)
    orden=np.argsort(-W,1)[:,:4]
    for j,b in enumerate(G.NOM):
        w=W[:,j]; i=np.nonzero((w>.01)&(orden==j).any(1))[0]
        if not len(i): continue
        g=o.vertex_groups.new(name=b)
        for x in np.unique(np.round(w[i],2)): g.add(i[np.round(w[i],2)==x].tolist(),float(x),"REPLACE")
    m=o.modifiers.new("sk","ARMATURE"); m.object=sk; o.parent=sk; return len(F)
def esqueleto():
    a=bpy.data.armatures.new("GRULLA_RIG"); o=bpy.data.objects.new("GRULLA_RIG",a); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.mode_set(mode="EDIT")
    for n,(h,t,p) in G.B.items(): e=a.edit_bones.new(n); e.head=h; e.tail=t; e.align_roll(Vector((0,0,1)) if abs(Vector(t).z-Vector(h).z)<abs((Vector(t)-Vector(h)).length)*.8 else Vector((0,-1,0))); e.parent=a.edit_bones[p] if p else None; e.use_deform=True
    bpy.ops.object.mode_set(mode="OBJECT"); return o
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); sk=esqueleto(); m=bpy.data.materials.new("x_color"); m.use_nodes=True; T=m.node_tree; T.nodes.clear(); b=T.nodes.new("ShaderNodeBsdfPrincipled"); s=T.nodes.new("ShaderNodeOutputMaterial"); T.links.new(b.outputs[0],s.inputs[0]); c=T.nodes.new("ShaderNodeVertexColor"); c.layer_name="Col"; T.links.new(c.outputs[0],b.inputs["Base Color"]); m.use_backface_culling=False
    for n,M in G.construye().items(): print(n,malla(n,M,sk,m))
    try: import grulla_c; grulla_c.hornea(sk)
    except ImportError: pass
    os.makedirs(R+"/export",exist_ok=True); bpy.ops.object.select_all(action="SELECT"); bpy.ops.export_scene.gltf(filepath=R+"/export/jefe_grulla.glb",export_format="GLB",export_vertex_color="ACTIVE",export_attributes=True,export_animations=bool(bpy.data.actions),export_animation_mode="ACTIONS",export_force_sampling=True,export_optimize_animation_size=True,export_skins=True,export_def_bones=False,export_yup=True); print(os.path.getsize(R+"/export/jefe_grulla.glb")//1024,"KB")
    if "guarda" in sys.argv: bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=R+"/blender/jefe_grulla.blend",compress=True)
if __name__=="__main__": main()
