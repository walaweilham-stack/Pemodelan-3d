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
 for p,i in zip(me.polygons,ids): p.material_index=i
 return ob
def limb(name,pts,rs):
 pts=[Vector(p) for p in pts]; v=[]; f=[]; ids=[]; N=9
 for j,(p,r) in enumerate(zip(pts,rs)):
  d=(pts[min(j+1,len(pts)-1)]-pts[max(j-1,0)]).normalized()
  u=d.cross(Vector((0,1,0))).normalized(); w=d.cross(u).normalized()
  for k in range(N):
   a=2*math.pi*k/N; v.append(p+r*(math.cos(a)*u+math.sin(a)*w))
 for j in range(len(pts)-1):
  for k in range(N):
   f.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k)); ids.append(random.choices([0,1,2],[1,5,2])[0])
 mesh(name,v,f,wood,ids)
# Continuous flared trunk with irregular buttress ridges
v=[]; f=[]; ids=[]; N=42
levels=[(0,.65,1.05),(.16,.64,.88),(.48,.58,.55),(.9,.51,.27),(1.4,.45,.10),(2.1,.42,.04),(2.9,.31,.02),(3.8,.21,0),(4.7,.06,0)]
for j,(z,r,flare) in enumerate(levels):
 for k in range(N):
  a=2*math.pi*k/N
  ridge=max(0,math.cos(7*a+.35+.12*j))**3
  rad=r+flare*ridge*(.85+.18*math.sin(3*a))
  v.append((.08*math.sin(z)+rad*math.cos(a),.04*z+rad*math.sin(a),z))
for j in range(len(levels)-1):
 for k in range(N):
  f.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k)); ids.append([0,1,1,2,1,1][k%6])
mesh('Flared trunk',v,f,wood,ids)
clusters=[(-2.15,-.25,3.35),(-1.5,-.9,3.9),(-2.25,.45,4.25),(-1.35,.2,4.9),(-.55,-.8,4.7),(.1,.15,5.55),(.85,.2,5.35),(1.6,.4,4.65),(2.25,-.1,3.85),(1.6,-.85,3.5),(.65,-.95,4.1),(-.4,1.15,4.65),(1.2,1.2,4.1),(-1.5,1.1,3.6)]
for x,y,z in clusters:
 start=1.7+(z-3.3)*.65
 limb('Bough',[(0,.08,start),(x*.36,y*.4,start+.55),(x*.72,y*.75,z-.5),(x,y,z)],[.25,.19,.11,.045])
v=[]; f=[]; ids=[]
for x,y,z in clusters:
 for layer in range(4):
  count=[13,19,23,26][layer]; rad=[.18,.42,.62,.72][layer]
  for k in range(count):
   a=2*math.pi*k/count+layer*.42+random.uniform(-.12,.12)
   d=Vector((math.cos(a),math.sin(a),0)); side=Vector((-d.y,d.x,0))
   base=Vector((x,y,z))+d*rad*.55+Vector((random.uniform(-.12,.12),random.uniform(-.12,.12),.24-layer*.16+random.uniform(-.08,.08)))
   length=random.uniform(.42,.66); width=length*random.uniform(.55,.75)
   tip=base+d*length+Vector((0,0,-.13-layer*.035))
   mid=base+d*length*.48+Vector((0,0,.06))
   j=len(v); v.extend([base,mid+side*width*.5,tip,mid-side*width*.5,mid+Vector((0,0,.045))])
   f.extend([(j,j+1,j+4),(j+1,j+2,j+4),(j+2,j+3,j+4),(j+3,j,j+4)])
   tone=max(0,min(4,3-layer+random.choice([-1,0,0,1])))
   ids.extend([tone,tone,max(0,tone-1),max(0,tone-1)])
mesh('Layered foliage',v,f,greens,ids)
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
