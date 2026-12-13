"""Bake four multi-scale tropical crowns in Blender Cycles for distant forest instances."""
import bpy as b, numpy as np, os
s=b.context.scene
b.ops.object.select_all(action='SELECT')
b.ops.object.delete()
rng=np.random.default_rng(365)
b.ops.mesh.primitive_ico_sphere_add(subdivisions=1)
obj=b.context.object
m=obj.data
v=np.array([tuple(q.co) for q in m.vertices])
f=np.array([tuple(q.vertices) for q in m.polygons])
def ball(n):
    a=rng.normal(size=(n,3))
    return a/np.linalg.norm(a,axis=1)[:,None]*rng.random((n,1))**.38
groups=[]
for j in range(4):
    limbs=ball(20)*[.59,.54,.55]
    clusters=np.repeat(limbs,12,axis=0)+ball(240)*.245
    pts=np.repeat(clusters,24,axis=0)+ball(5760)*.123
    pts[:,2]*=[.91,.71,1.06,.89][j]
    groups.append(pts+[2.25*(j-1.5),0,0])
points=np.concatenate(groups)
verts=points[:,None,:]+v[None,:,:]*rng.uniform(.024,.094,(len(points),1,1))*rng.uniform(.47,1.27,(len(points),len(v),3))
faces=(f[None,:,:]+np.arange(len(points))[:,None,None]*len(v)).reshape(-1,3)
m.clear_geometry()
m.from_pydata(verts.reshape(-1,3).tolist(),[],faces.tolist())
m.polygons.foreach_set('use_smooth',np.ones(len(faces),bool))
b.ops.object.camera_add(location=(0,-10,0),rotation=(np.pi/2,0,0))
s.camera=b.context.object
s.camera.data.type='ORTHO'
s.camera.data.ortho_scale=9
b.ops.object.light_add(type='SUN',rotation=(.65,-.78,0))
sun=b.context.object.data
sun.energy=4.5
sun.angle=.25
s.world.color=(.42,.42,.42)
s.world.use_nodes=True
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.41,.41,.41,1)
s.render.engine='CYCLES'
s.cycles.samples=6
s.cycles.max_bounces=1
s.render.film_transparent=True
s.render.resolution_percentage=100
s.render.resolution_x=1536
s.render.resolution_y=384
s.render.image_settings.color_mode='RGBA'
s.render.filepath=os.path.abspath('cache/canopy.png')
b.ops.render.render(write_still=True)
