import subprocess as sp
from PIL import Image
import numpy as np

def camera(name,src,n):
    picture=Image.open(src).convert("RGBA")
    if name=="island":
        elevation=np.asarray(Image.open("cache/oahu-height.png"),dtype=np.float32)
        picture.putalpha(Image.fromarray(np.clip(elevation/5,0,255).astype("uint8")))
    shader=sp.Popen(["cache/camera",name,str(n),*map(str,picture.size)],stdin=sp.PIPE,stdout=sp.PIPE)
    shader.stdin.write(picture.tobytes())
    shader.stdin.close()
    return shader
