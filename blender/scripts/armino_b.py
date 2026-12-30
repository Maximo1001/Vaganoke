"""El armiño: arma el esqueleto, hornea animaciones y exporta. Uso: python armino_b.py [guarda]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, grulla_b as Gb, armino_a as Ar
Gb.G=Ar; R=Gb.R
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); sk=Gb.esqueleto(); m=bpy.data.materials.new("x_color"); m.use_nodes=True; T=m.node_tree; T.nodes.clear(); b=T.nodes.new("ShaderNodeBsdfPrincipled"); s=T.nodes.new("ShaderNodeOutputMaterial"); T.links.new(b.outputs[0],s.inputs[0]); c=T.nodes.new("ShaderNodeVertexColor"); c.layer_name="Col"; T.links.new(c.outputs[0],b.inputs["Base Color"]); m.use_backface_culling=False
    for n,M in Ar.construye().items(): print(n,Gb.malla(n,M,sk,m))
    try: import armino_c; armino_c.hornea(sk)
    except ImportError as e: print("sin animaciones",e)
    f=R+"/export/jefe_armino.glb"; os.makedirs(R+"/export",exist_ok=True); bpy.ops.object.select_all(action="SELECT"); bpy.ops.export_scene.gltf(filepath=f,export_format="GLB",export_vertex_color="ACTIVE",export_attributes=True,export_animations=bool(bpy.data.actions),export_animation_mode="ACTIONS",export_force_sampling=True,export_optimize_animation_size=True,export_skins=True,export_def_bones=False,export_yup=True); print(os.path.getsize(f)//1024,"KB")
    if "guarda" in sys.argv: bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=R+"/blender/jefe_armino.blend",compress=True)
if __name__=="__main__": main()
