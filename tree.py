import bpy, math, random
from mathutils import Vector
random.seed(42)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
def mat(n,c):
 m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); return m
bark=mat('Warm bark',(0.24,0.12,0.055))
greens=[mat('Foliage '+str(i),c) for i,c in enumerate([(0.055,0.20,0.055),(0.10,0.32,0.075),(0.19,0.43,0.09),(0.31,0.53,0.12)])]
def branch(a,b,r,s):
 a,b=Vector(a),Vector(b); d=b-a
 bpy.ops.mesh.primitive_cone_add(vertices=8,radius1=r,radius2=s,depth=d.length,location=(a+b)/2)
 o=bpy.context.object; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); o.data.materials.append(bark)
branch((0,0,0),(.15,0,2.5),.42,.23)
branch((.15,0,2.5),(.05,.1,4.1),.23,.09)
for i in range(7):
 t=i*2*math.pi/7
 branch((0,0,.35),(.85*math.cos(t),.85*math.sin(t),.04),.19,.025)
# Layered, irregular leaf sprays: folded pointed leaves, not spherical blobs.
verts=[]; faces=[]; mids=[]
def leaf(p,angle,length,width,tilt,mi):
 p=Vector(p); u=Vector((math.cos(angle),math.sin(angle),tilt)).normalized()*length
 v=Vector((-math.sin(angle),math.cos(angle),0))*width
 k=len(verts)
 verts.extend([p,p+u*.42+v,p+u*.55+Vector((0,0,width*.28)),p+u*.42-v,p+u])
 faces.extend([(k,k+1,k+2),(k,k+2,k+3),(k+1,k+4,k+2),(k+2,k+4,k+3)])
 mids.extend([mi]*4)
for i in range(13):
 t=i*2.39996; rad=1.65*math.sqrt((i+1)/13)
 z=4.9-0.65*(rad/1.65)+random.uniform(-.22,.25)
 c=Vector((rad*math.cos(t),rad*math.sin(t),z))
 base=Vector((.12,0,2.2+random.random()*1.1))
 joint=base.lerp(c,.62); joint.z-=.25
 branch(base,joint,.14,.08); branch(joint,c,.08,.025)
 for j in range(11):
  a=j*2.39996+random.random()*.3
  rr=.72*math.sqrt((j+1)/11)
  q=c+Vector((rr*math.cos(a),rr*math.sin(a),random.uniform(-.28,.32)))
  for k in range(15):
   ang=k*2.39996+random.random()*.4
   pos=q+Vector((random.uniform(-.12,.12),random.uniform(-.12,.12),random.uniform(-.10,.10)))
   leaf(pos,ang,random.uniform(.30,.53),random.uniform(.09,.16),random.uniform(-.45,.55),random.choices(range(4),[2,5,4,1])[0])
mesh=bpy.data.meshes.new('Leaf sprays'); mesh.from_pydata(verts,[],faces); mesh.update()
o=bpy.data.objects.new('Layered foliage',mesh); bpy.context.collection.objects.link(o)
for m in greens: mesh.materials.append(m)
for p,mi in zip(mesh.polygons,mids): p.material_index=mi
bpy.ops.export_scene.gltf(filepath='tree.glb',export_format='GLB')
