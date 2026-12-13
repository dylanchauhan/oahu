import bpy as b
s=b.context.scene
p=b.context.preferences.addons['cycles'].preferences
p.compute_device_type='METAL'
p.refresh_devices()
assert any(d.type=='METAL' for d in p.devices)
for d in p.devices:d.use=d.type=='METAL'
s.cycles.device='GPU'
s.render.use_persistent_data=True
s.cycles.max_bounces=1
s.cycles.use_denoising=False
import os, math
from mathutils import Vector,Quaternion
s.render.resolution_x=3840
s.render.resolution_y=2160
s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG'
s.render.image_settings.quality=91
s.render.filepath=os.path.abspath('valley/uhd')
s.frame_start=1
s.frame_end=360
s.cycles.samples=3
s.cycles.seed=26
s.cycles.use_animated_seed=False
c=s.camera
c.animation_data_clear()
c.data.animation_data_clear()
c.rotation_mode='QUATERNION'
for f in range(1,361):
 t=(f-1)/359
 pos=Vector((662-622*t,1630-419*t+54*math.sin(math.pi*t),169-77*math.sin(3.37*t)+57*t*t))
 aim=Vector((-830-170*t,1090-490*t,240+80*t*t))
 c.location=pos
 c.rotation_quaternion=(aim-pos).to_track_quat('-Z','Y') @ Quaternion((0,0,1),.044*math.sin(t*5-.7))
 c.data.lens=33-7*math.sin(2.72*t)
 c.keyframe_insert('location',frame=f)
 c.keyframe_insert('rotation_quaternion',frame=f)
 c.data.keyframe_insert('lens',frame=f)
s.render.use_overwrite=False
b.ops.render.render(animation=True)
