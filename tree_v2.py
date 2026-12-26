import bpy, math, random
from mathutils import Vector
random.seed(42)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
def mat(n,c):
 m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.use_nodes=True; bs=m.node_tree.nodes.get('Principled BSDF'); bs.inputs['Base Color'].default_value=(*c,1); bs.inputs['Roughness'].default_value=.85; return m
wood=[mat('Bark '+str(i),c) for i,c in enumerate([(0.22,.075,.028),(.34,.13,.045),(.46,.21,.075)])]
greens=[mat('Leaf '+str(i),c) for i,c in enumerate([(.025,.14,.035),(.045,.24,.035),(.10,.36,.025),(.23,.52,.035),(.39,.65,.055)])]
def mesh(n,v,f,mats,ids):
 me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); me.update()
 ob=bpy.data.objects.new(n,me); bpy.context.collection.objects.link(ob)
 for m in mats: me.materials.append(m)
 for p,i in zip(me.polygons,ids):
  p.material_index=i; p.use_smooth=True
 return ob

def limb(name,pts,rs):
 pts=[Vector(p) for p in pts]; v=[]; f=[]; ids=[]; N=14
 for j,(p,r) in enumerate(zip(pts,rs)):
  d=(pts[min(j+1,len(pts)-1)]-pts[max(j-1,0)]).normalized()
  u=d.cross(Vector((0,1,0))).normalized(); w=d.cross(u).normalized()
  for k in range(N):
   a=math.tau*k/N; v.append(p+r*(math.cos(a)*u+math.sin(a)*w))
 for j in range(len(pts)-1):
  for k in range(N):
   f.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k)); ids.append(1)
 ob=mesh(name,v,f,wood,ids)
 for p in ob.data.polygons: p.use_smooth=True
limb('Trunk',[(0,0,0),(.04,0,.3),(.1,0,.8),(.04,.08,1.5),(-.12,.1,2.3),(.02,.15,3.2),(.2,.1,4.3)],[.8,.65,.48,.4,.34,.23,.09])
for a in [0.2,1.3,2.5,3.3,4.5,5.6]:
 x=math.cos(a); y=math.sin(a); L=random.uniform(1.05,1.55)
 limb('Root',[(.12*x,.12*y,.85),(.5*x,.5*y,.32),(.8*L*x,.8*L*y,.12),(L*x,L*y,.035)],[.26,.29,.16,.035])
v=[]; f=[]; ids=[]
def leaf(base,d,L,W,tone):
 d=d.normalized(); side=d.cross(Vector((0,0,1))).normalized(); mid=base+d*L*.48
 j=len(v); v.extend([base,mid+side*W,base+d*L,mid-side*W,mid+Vector((0,0,.035))])
 f.extend([(j,j+1,j+4),(j+1,j+2,j+4),(j+2,j+3,j+4),(j+3,j,j+4)]); ids.extend([tone]*4)
for i in range(17):
 a=i*2.399; rad=2.05*math.sqrt((i+.4)/17); z=5.4-.53*rad+random.uniform(-.3,.3)
 x=rad*math.cos(a); y=rad*.75*math.sin(a)
 start=Vector((0,.1,2.1+(z-4)*.65)); end=Vector((x,y,z))
 limb('Bough',[start,start.lerp(end,.45)+Vector((0,0,.18)),end],[.21,.14,.055])
 for j in range(8):
  az=a+j*2.399; d=Vector((math.cos(az),math.sin(az),random.uniform(-.35,.45)))
  tip=end+d*random.uniform(.45,.85)
  limb('Twig',[end,end.lerp(tip,.5)+Vector((0,0,.1)),tip],[.047,.028,.009])
  for k in range(22):
   t=random.uniform(.15,1.12); base=end.lerp(tip,t)+Vector((random.uniform(-.18,.18),random.uniform(-.18,.18),random.uniform(-.16,.22)))
   ang=az+random.uniform(-1.7,1.7)
   leaf(base,Vector((math.cos(ang),math.sin(ang),random.uniform(-.6,.55))),random.uniform(.22,.38),random.uniform(.07,.12),random.choices([0,1,2,3,4],[1,3,6,3,1])[0])
mesh('Leaves',v,f,greens,ids)
bpy.ops.object.camera_add(location=(8,-13,8))
cam=bpy.context.object; cam.rotation_euler=(Vector((0,0,2.8))-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.type='ORTHO'; cam.data.ortho_scale=8.3; bpy.context.scene.camera=cam
for loc,power,size in [((1,-6,10),1700,7),((-5,2,7),1100,6)]:
 bpy.ops.object.light_add(type='AREA',location=loc); o=bpy.context.object; o.data.energy=power; o.data.shape='DISK'; o.data.size=size; o.rotation_euler=(Vector((0,0,3))-o.location).to_track_quat('-Z','Y').to_euler()
s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=16
s.world.color=(.055,.055,.055); s.render.resolution_x=900; s.render.resolution_y=900; s.render.resolution_percentage=100
s.view_settings.view_transform='AgX'
s.render.filepath='output/preview.png'
import os
os.makedirs('output',exist_ok=True)
bpy.ops.render.render(write_still=True)

# Export only tree geometry for mobile viewers
bpy.ops.object.select_all(action='DESELECT')
for ob in bpy.context.scene.objects:
 if ob.type=='MESH': ob.select_set(True)
bpy.ops.export_scene.gltf(filepath='output/pohon.glb',export_format='GLB',use_selection=True)
