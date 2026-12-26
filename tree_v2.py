import bpy, math, os
from mathutils import Vector
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
def mat(n,c,metal=0,em=0):
 m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.use_nodes=True
 b=m.node_tree.nodes.get('Principled BSDF'); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Metallic'].default_value=metal
 b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=em
 return m
cream=mat('Porcelain',(.8,.86,.79),.25)
dark=mat('Graphite',(.025,.045,.07),.55)
cyan=mat('Cyan',(.02,.7,.85),.25,1.5)
orange=mat('Amber',(1,.24,.035),.3)
def finish(o,m):
 o.data.materials.append(m)
 return o
def cube(n,p,scale,m,b):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p); o=bpy.context.object; o.name=n; o.scale=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 mod=o.modifiers.new('Rounded edges','BEVEL'); mod.width=b; mod.segments=5
 bpy.ops.object.modifier_apply(modifier=mod.name)
 mod=o.modifiers.new('Normals','WEIGHTED_NORMAL'); bpy.ops.object.modifier_apply(modifier=mod.name)
 return finish(o,m)
def ball(n,p,scale,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,location=p); o=bpy.context.object; o.name=n; o.scale=scale
 for f in o.data.polygons:f.use_smooth=True
 return finish(o,m)
cube('Body',(0,0,1.12),(1.1,.65,.9),cream,.23)
cube('Chest',(0,-.34,1.2),(.63,.12,.43),dark,.12)
ball('Core',(0,-.43,1.2),(.17,.06,.17),cyan)
ball('Neck',(0,0,1.65),(.22,.22,.23),dark)
cube('Head',(0,0,2.25),(1.55,.87,1.05),cream,.29)
cube('Visor',(0,-.43,2.27),(1.27,.17,.61),dark,.18)
for x in [-.32,.32]:
 cube('Eye',(x,-.53,2.29),(.19,.055,.32),cyan,.08)
for x in [-1,1]:
 ball('Ear',(x*.8,0,2.25),(.18,.29,.29),orange)
 ball('Shoulder',(x*.62,0,1.43),(.24,.24,.24),dark)
 cube('Arm',(x*.81,0,1.13),(.32,.43,.55),cream,.14)
 ball('Hand',(x*.83,-.02,.8),(.23,.25,.24),dark)
 ball('Hip',(x*.31,0,.7),(.21,.23,.22),dark)
 cube('Leg',(x*.32,0,.46),(.36,.4,.43),cream,.12)
 cube('Boot',(x*.32,-.12,.19),(.49,.75,.36),dark,.14)
 cube('Sole',(x*.32,-.12,.055),(.5,.76,.11),orange,.05)
ball('Antenna',(.48,0,2.86),(.07,.07,.25),dark)
ball('Tip',(.48,0,3.08),(.13,.13,.13),orange)
bpy.ops.object.camera_add(location=(4,-7,4.2)); cam=bpy.context.object; cam.rotation_euler=(Vector((0,0,1.5))-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.type='ORTHO'; cam.data.ortho_scale=4.3; bpy.context.scene.camera=cam
for loc,power,size in [((1,-5,7),800,5),((-4,1,5),600,4)]:
 bpy.ops.object.light_add(type='AREA',location=loc); o=bpy.context.object; o.data.energy=power; o.data.size=size; o.rotation_euler=(Vector((0,0,1.4))-o.location).to_track_quat('-Z','Y').to_euler()
s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=16; s.world.color=(.12,.12,.12); s.render.resolution_x=800; s.render.resolution_y=800; s.render.resolution_percentage=100
os.makedirs('output',exist_ok=True); s.render.filepath='output/preview.png'; bpy.ops.render.render(write_still=True)
bpy.ops.object.select_all(action='DESELECT')
for o in s.objects:
 if o.type=='MESH':o.select_set(True)
bpy.ops.export_scene.gltf(filepath='output/pohon.glb',export_format='GLB',use_selection=True)
