"""Convert the USGS exports to the raw buffers read by Blender."""
from pathlib import Path
from PIL import Image
import shutil
base = Path('cache')
with Image.open(base/'kualoa.tif') as h:
    assert h.size == (2048,2048) and h.mode == 'F'
    (base/'height').write_bytes(h.tobytes())
with Image.open(base/'kualoa.jpg') as terrain:
    (base/'color').write_bytes(terrain.resize((2048,2048)).convert('RGB').tobytes())
shutil.copyfile(base/'kloofendal_48d_partly_cloudy_puresky.jpg',base/'sky-full.jpg')
