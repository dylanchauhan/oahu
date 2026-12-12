"""Build an original animated Pacific wahoo ('ono) GLB with NumPy.

Anatomy references
https://www.fisheries.noaa.gov/species/pacific-wahoo
https://commons.wikimedia.org/wiki/File:Acanthocybium_solandri.PNG (Robbie Cada, PD)
https://iccat.int/Documents/SCRS/Manual/CH2/2_1_10_10_WAH_ENG.pdf
The fish faces -X in glTF, with Y up. Units are metres.
"""
import json
from pathlib import Path
import struct
import numpy as np


def mesh():
    vertices, colors, faces = [], [], []

    def surface(x, y, z, color, wrap=False):
        x, y, z = np.broadcast_arrays(x, y, z)
        n, m = x.shape
        p = np.arange(n * m).reshape(n, m) + len(vertices)
        vertices.extend(np.column_stack([arr.ravel() for arr in (x, y, z)]))
        colors.extend(np.broadcast_to(color, (n, m, 3)).reshape(-1, 3))
        if wrap:
            p = np.column_stack([p, p[:, 0]])
        a, b, c, d = (j.flatten() for j in (p[:-1,:-1], p[:-1,1:], p[1:,1:], p[1:,:-1]))
        faces.extend(np.column_stack([a, b, c]))
        faces.extend(np.column_stack([c, d, a]))

    # Profile stations in fractions of total length, top and bottom ordinates.
    s = [0, .011, .07, .13, .2, .27, .38, .46, .55, .63, .72, .82, .88, .92, .95]
    def top(x):
        return np.interp(x, s, [.011, .024, .038, .052, .063, .071, .071, .067, .061,
                                  .053, .040, .025, .017, .014, .005])
    def bottom(x):
        return np.interp(x, s, [.007, .001, -.012, -.027, -.042, -.054, -.063, -.066,
                                  -.062, -.054, -.041, -.026, -.016, -.012, -.004])
    x = np.linspace(0, .95, 321)[:,None]
    theta = np.linspace(0, 2*np.pi, 40, endpoint=False)[None,:]
    f = np.cos(theta)
    y = (top(x) + bottom(x) + (top(x)-bottom(x)) * f)/2
    z = np.sin(theta) * (top(x) - bottom(x)) * .36
    silver = np.array([218, 232, 233])
    blue = np.array([9, 50, 86])
    t = np.clip((f+.65)/1.6, 0, 1)[...,None]**1.35
    scale = silver*(1-t) + blue*t
    u = (x-.214)/.669 * 27 + .13*np.sin(15*f+45*x) + .12*np.sin(140*x)
    bars = np.clip(.5+.5*np.cos(2*np.pi*u),0,1)**2
    bars *= np.clip(3*(f+.57+.17*np.sin(x*162)),0,1) * ((u>-.5)&(u<26.5))
    pigment = scale*(1-.79*bars[...,None]) + np.array([7,34,96])*.79*bars[...,None]
    mouth = (x<.118)&(np.abs(y-.009+.11*x)<.0029)
    gill = (x>.15)&(x<.215)&(np.abs(x-.20+11*(y-.006)**2)<.0024)
    pigment[mouth|gill] *= .25
    surface(x, y, z, pigment, True)
    for side in [1,-1]:
        # Eye socket, amber iris, black pupil and glint.
        for r,depth,color in [(.016,.025,[12,31,42]),(.013,.028,[189,166,97]),
                              (.009,.032,[2,10,17]),(.002,.036,[241,251,255])]:
            h = np.linspace(-1.563,1.563,19)[:,None]
            shift = .003 if r==.002 else 0.
            surface(.109+np.sin(h)*r-shift, .026+np.cos(h)*f*r+shift,
                    side*depth+.0042*np.cos(h)*np.sin(theta),color,True)

    # Medial fins, swept falcate tail and blue-grey paired fins.
    def sail(rows, color):
        rows = np.asarray(rows)
        surface(rows[:,[0,3]], rows[:,[1,4]], rows[:,[2,5]], color)

    slate = np.array([42, 81, 102])
    rays = np.linspace(0,1,51)
    sail([(a,top(a)-.004,0,a+.018,top(a)+.046*np.sqrt(1-r**8)*(.94+.06*np.cos(r*50*np.pi)),0)
          for r,a in zip(rays,.238+.29*rays)],slate)
    for sign in (1,-1):
        outer = top if sign==1 else bottom
        start = .59 if sign==1 else .606
        sail([(a,outer(a)-.005*sign,0,a+.049*(1-r),outer(a)+sign*.041*(1-r)**2,0)
              for r,a in zip(rays,start+.084*rays)],slate)
        for a in np.linspace(.684,.913,9):
            sail([(a,outer(a)-.004*sign,0,a+.014,outer(a)+.009*sign,0),
                  (a+.023,outer(a+.023)-.003*sign,0,a+.024,outer(a)-.001*sign,0)],slate)
        sail([(.911+.089*r**1.6,sign*.118*r,0,.954+.046*r**1.9,sign*.118*r,0)
              for r in np.linspace(0,.999,20)],slate)
        sail([(.213,.024,sign*.035,.27,.034,sign*.081),
              (.225,.015,sign*.042,.311,.023,sign*.096),
              (.237,-.003,sign*.043,.28,.013,sign*.081)],slate)
        sail([(.231,-.043,sign*.012,.266,-.091,sign*.031),
              (.263,-.049,sign*.014,.272,-.07,sign*.028)],slate)
    pos = np.array(vertices)
    pos[:,0] -= .5
    return pos*1.34, np.array(faces), (np.array(colors)/255.)**2.2


def write(path):
    pos, faces, colors = mesh()
    normal = np.zeros_like(pos)
    a,b,c = pos[faces].transpose(1,0,2)
    fn = np.cross(b-a,c-a)
    for indices in faces.T:
        np.add.at(normal,indices,fn)
    norms = np.linalg.norm(normal,axis=1)
    normal[norms<1e-12] = [0,0,1]
    normal /= np.linalg.norm(normal,axis=1)[:,None]
    data, views, accessors = bytearray(), [], []

    def add(arr, kind="VEC3", component=5126):
        raw = np.asarray(arr,dtype="<f4" if component==5126 else "<u2")
        views.append(dict(buffer=0, byteOffset=len(data), byteLength=raw.nbytes))
        data.extend(raw.tobytes())
        data.extend(bytes(-len(data)%4))
        accessors.append(dict(bufferView=len(views)-1, count=len(raw), type=kind,
                              componentType=component, min=np.atleast_1d(raw.min(axis=0)).tolist(),
                              max=np.atleast_1d(raw.max(axis=0)).tolist()))
        return len(accessors)-1

    primitive = dict(attributes=dict(POSITION=add(pos),NORMAL=add(normal),COLOR_0=add(colors)),
                     indices=add(faces.flatten(),"SCALAR",5123), material=0)
    u = pos[:,0]/1.34 + .5
    # Four cardinal phases with nonnegative blend weights form one smooth loop.
    phase = np.arange(4)*np.pi/2
    def flex(p):
        d = np.zeros_like(pos)
        d[:,2] = (.008 + .104*u**3.2)*np.sin(p-4.7*u)
        return d
    primitive["targets"] = [dict(POSITION=add(flex(p))) for p in phase]
    sample = np.linspace(0,1,33)
    weights = np.maximum(np.cos(2*np.pi*sample[:,None]-phase),0)
    animation = dict(name="Glide", samplers=[dict(input=add(sample*.64,"SCALAR"),
                      output=add(weights.flatten(),"SCALAR"))],
                     channels=[dict(sampler=0,target=dict(node=0,path="weights"))])
    gltf = dict(asset=dict(version="2.0"), scene=0,scenes=[dict(nodes=[0])],
                nodes=[dict(name="Pacific wahoo",mesh=0)],
                meshes=[dict(primitives=[primitive],weights=[1,0,0,0])],
                materials=[dict(doubleSided=True,pbrMetallicRoughness=dict(
                    metallicFactor=.28, roughnessFactor=.35))], animations=[animation],
                buffers=[dict(byteLength=len(data))],bufferViews=views,accessors=accessors)
    meta = json.dumps(gltf,separators=(',',':')).encode()
    meta += b' '*(-len(meta)%4)
    out = struct.pack("<4sIIII",b"glTF",2,len(meta)+len(data)+28,len(meta),0x4e4f534a)
    path.write_bytes(out+meta+struct.pack("<II",len(data),0x004e4942)+data)


if __name__=="__main__":
    write(Path("ono.glb"))
