import bpy as b,numpy as np,os
from mathutils import Vector
s=b.context.scene
b.ops.object.select_all(action='SELECT')
b.ops.object.delete()
s.render.engine='CYCLES'
s.cycles.samples=6
s.cycles.max_bounces=2
s.cycles.use_denoising=True
s.render.resolution_x=1920
s.render.resolution_y=1080
s.render.resolution_percentage=100
s.render.fps=60
s.frame_end=300
h=np.fromfile('height','f').reshape(2048,2048)
h[~np.isfinite(h)|(h>1300)|(h<0)]=0
h=h[160:1376:2,128:1664:2]
y,x=np.indices(h.shape)
pts=np.stack(((x*2+128-1024)*4.65,(1024-y*2-160)*4.97,h*1.1),axis=-1)
n=h.shape[1]
i=(y*n+x)[:-1,:-1].flatten()
m=b.data.meshes.new('USGS Kualoa')
m.from_pydata(pts.reshape(-1,3).tolist(),[],np.stack([i,i+n,i+n+1,i+1],axis=1).tolist())
m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),bool))
o=b.data.objects.new('Valley',m)
s.collection.objects.link(o)
mat=b.data.materials.new('Forest')
m.materials.append(mat)
mat.use_nodes=True
t=mat.node_tree
def node(name):return t.nodes.new('ShaderNode'+name)
link=t.links.new
uv=node('TexCoord')
mapn=node('Mapping')
mapn.inputs['Location'].default_value=(.0625,1-1374/2048,0)
mapn.inputs['Scale'].default_value=(1534/2048,1214/2048,1)
link(uv.outputs['Generated'],mapn.inputs[0])
im=node('TexImage')
im.image=b.data.images.load(os.path.abspath('kualoa.jpg'))
link(mapn.outputs[0],im.inputs[0])
p=t.nodes.get('Principled BSDF')
p.inputs['Roughness'].default_value=.95
p.inputs['Specular IOR Level'].default_value=.13
link(im.outputs[0],p.inputs[0])
noise=node('TexNoise')
noise.inputs['Scale'].default_value=1200
noise.inputs['Detail'].default_value=3
bump=node('Bump')
bump.inputs['Distance'].default_value=2
link(noise.outputs[0],bump.inputs['Height'])
link(bump.outputs[0],p.inputs['Normal'])
d=node('MapRange')
d.inputs[2].default_value=14000
link(node('CameraData').outputs[2],d.inputs[0])
mix=node('MixShader')
e=node('Emission')
e.inputs[0].default_value=(.36,.52,.7,1)
link(d.outputs[0],mix.inputs[0])
link(p.outputs[0],mix.inputs[1])
link(e.outputs[0],mix.inputs[2])
link(mix.outputs[0],t.nodes.get('Material Output').inputs[0])
s.world.use_nodes=True
rgb=np.fromfile('color','uint8').reshape(2048,2048,3)[160:1376:2,128:1664:2]
rng=np.random.default_rng(55)
mask=(rgb[:,:,1]<95)&(rgb[:,:,1]>22)&(rgb[:,:,0]<rgb[:,:,1]*1.08)&(h>10)&(x<450)&(y>135)&(y<540)
base=pts[mask&(np.hypot(*np.gradient(h))<6)]
b.ops.mesh.primitive_ico_sphere_add(subdivisions=1)
tree=b.context.object
tm=tree.data
v=np.array([tuple(q.co) for q in tm.vertices])
faces=np.array([tuple(q.vertices) for q in tm.polygons])
base=base[rng.integers(len(base),size=22000)]
r0=rng.uniform(2,5,(len(base),1));base=np.repeat(base,5,axis=0);r0=np.repeat(r0,5,axis=0);base+=rng.uniform(-1,1,base.shape)*r0*[1,1,.42];r=r0[:,:,None]*rng.uniform(.53,.91,(len(base),1,1))
verts=base[:,None,:]+rng.uniform(-.45,.45,(len(base),1,3))+r*(v[None,:,:]*rng.uniform(.72,1.25,(len(base),len(v),1))+[0,0,.64])
ff=(faces[None,:,:]+len(v)*np.arange(len(base))[:,None,None]).reshape(-1,3)
tm.clear_geometry()
tm.vertices.add(verts.size//3)
tm.vertices.foreach_set('co',verts.astype('f').ravel())
tm.loops.add(ff.size)
tm.loops.foreach_set('vertex_index',ff.astype('i').ravel())
tm.polygons.add(len(ff))
tm.polygons.foreach_set('loop_start',np.arange(0,ff.size,3,dtype='i'))
tm.polygons.foreach_set('use_smooth',np.ones(len(ff),bool))
tm.update()
tm.materials.append(mat.copy())
tt=tm.materials[0].node_tree
pp=tt.nodes.get('Principled BSDF')
tt.links.remove(pp.inputs[0].links[0])
pp.inputs[0].default_value=(.045,.086,.017,1)
tt.nodes.get('Noise Texture').inputs['Scale'].default_value=5200
w=s.world.node_tree
env=w.nodes.new('ShaderNodeTexEnvironment')
env.image=b.data.images.load(os.path.abspath('sky-full.jpg'))
w.links.new(env.outputs[0],w.nodes['Background'].inputs[0])
w.nodes['Background'].inputs[1].default_value=1.0
b.ops.object.light_add(type='SUN')
sun=b.context.object
sun.rotation_euler=Vector((-.75,.6,-.48)).to_track_quat('-Z','Y').to_euler()
sun.data.energy=8
sun.data.color=(1,.72,.43)
sun.data.angle=.07
b.ops.object.camera_add()
c=s.camera=b.context.object
c.data.clip_end=20000
for f,pos,look,lens in [(1,(610,1610,163),(-810,1020,235),32),(150,(335,1500,125),(-870,900,250),26),(300,(85,1260,225),(-960,640,310),30)]:
 c.location=pos
 c.rotation_euler=(Vector(look)-c.location).to_track_quat('-Z','Y').to_euler()
 c.data.lens=lens
 c.keyframe_insert('location',frame=f)
 c.keyframe_insert('rotation_euler',frame=f)
 c.data.keyframe_insert('lens',frame=f)
