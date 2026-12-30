"""La escena de la derrota: la katana hincada en la tierra y el sombrero colgado de la empuñadura."""
import bpy, os, sys, numpy as np
from mathutils import Vector as V, Matrix as M
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); bpy.ops.wm.open_mainfile(filepath=R+"/blender/protagonista_juego.blend"); D=bpy.data.objects
for i in bpy.data.images:
    t=R+"/blender/texturas/"+os.path.basename(i.filepath.replace("\\","/")) if i.filepath else ""
    if t and os.path.exists(t): i.filepath=t; i.reload()
A=V((.165,-.150,1.118)); X=(V((.245,.52,.855))-A).normalized(); L=[]
from scipy.spatial import cKDTree
P=D["PROTA"]; 
if P.data.shape_keys: P.shape_key_clear()
P.modifiers.clear(); W=np.array(P.matrix_world); co=np.empty(len(P.data.vertices)*3); P.data.vertices.foreach_get("co",co); co=co.reshape(-1,3)@W[:3,:3].T+W[:3,3]
def pts(n): o=D[n]; m=np.array(o.matrix_world); v=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get("co",v); return v.reshape(-1,3)@m[:3,:3].T+m[:3,3]
def copia(ns,mat):
    t=cKDTree(np.concatenate([pts(n) for n in ns])); cerca=t.query(co)[0]<.0012; q=P.copy(); q.data=P.data.copy(); q.parent=None; bpy.context.scene.collection.objects.link(q); import bmesh; b=bmesh.new(); b.from_mesh(q.data); b.verts.ensure_lookup_table(); bmesh.ops.delete(b,geom=[v for v in b.verts if not cerca[v.index]],context="VERTS"); b.to_mesh(q.data); b.free(); q.vertex_groups.clear(); q.data.transform(mat@P.matrix_world); q.matrix_world=M.Identity(4); L.append(q); print(ns,len(q.data.polygons)); return q
rot=X.rotation_difference(V((.13,.05,-1)).normalized()).to_matrix().to_4x4(); esp=M.Translation(V((0,0,.60)))@rot@M.Translation(-A)
copia(("HOJA","PUNO"),esp)
c=D["SOMBRERO"]; bb=[c.matrix_world@V(b) for b in c.bound_box]; ct=sum(bb,V())/8; top=max(b.z for b in bb); print("sombrero",ct,top)
alto=V((-.035,-.012,.90)); so=M.Translation(alto)@M.Rotation(np.radians(24),4,"Y")@M.Rotation(np.radians(-15),4,"X")@M.Translation(-V((ct.x,ct.y,top-.05)))
copia(("SOMBRERO","SOMBRERO_ARRIBA"),so)
for o in bpy.context.view_layer.objects: o.select_set(False)
for o in L: o.select_set(True)
bpy.context.view_layer.objects.active=L[0]; bpy.ops.object.join(); L[0].name="TUMBA"
bpy.ops.export_scene.gltf(filepath=R+"/export/tumba.glb",use_selection=True,export_format="GLB",export_image_format="JPEG",export_image_quality=88,export_vertex_color="ACTIVE",export_animations=False,export_yup=True); print(os.path.getsize(R+"/export/tumba.glb")//1024,"KB")
