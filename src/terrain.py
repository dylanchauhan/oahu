"""Rebuild the aligned Oʻahu digital terrain model and Landsat color texture.

Run this in an empty working directory. Only numpy and Pillow are needed.
The two surfaces have identical north-up UVs and square ~18.2 m texels.
The color mosaic is a presentation raster. Its approximate affine fit to
Skadi was calibrated with cross-correlations of terrain hillshade and
green channel detail over the Koʻolau and Waiʻanae ranges.
"""
import gzip
from pathlib import Path
from urllib.request import urlopen

import numpy as np
from PIL import Image

LANDSAT = ("https://assets.science.nasa.gov/dynamicimage/assets/science/missions/"
           "landsat/2024/01/Oahu_2023_150dpi_True432.tif?w=5600&h=3926&fit=clip&fm=jpg&q=96")
SKADI = "https://s3.amazonaws.com/elevation-tiles-prod/skadi/N21/"
WIDTH, HEIGHT = 4480, 3200
LEFT, TOP = 392, 208
# From arcseconds east and south of (158 W, 21.5 N) to mosaic pixel centers.
TRANSFORM = np.array([[1.58563, 0.01106, 2527.9244 - LEFT],
                      [-0.00985, 1.69134, 1731.5940 - TOP],
                      [0., 0., 1.]])


def uv(lon, lat):
    xy = TRANSFORM @ [(lon + 158) * 3600, (21.5 - lat) * 3600, 1.]
    return (xy[:2] + .5) / (WIDTH, HEIGHT)


def fetch(path, url):
    path = Path(path)
    if not path.exists():
        with urlopen(url, timeout=90) as response:
            path.write_bytes(response.read())
    return path


def tile(w):
    filename = f"N21W{w}.hgt.gz"
    with gzip.open(fetch(filename, SKADI + filename), "rb") as f:
        return np.frombuffer(f.read(), ">i2").reshape(3601, 3601)


def main():
    with Image.open(fetch("landsat.jpg", LANDSAT)) as color:
        if color.size != (5609, 3926):
            raise ValueError("Unexpected NASA raster dimensions")
        tex = color.crop((LEFT, TOP, LEFT + WIDTH, TOP + HEIGHT))
        tex.save("oahu.jpg", quality=97, subsampling=0)
    # Concatenate the adjacent one-degree tiles without duplicating the seam.
    elevation = np.concatenate((tile(159)[:, 2000:3600], tile(158)[:, :1700]),
                               axis=1).clip(min=0).astype(np.float32)
    m = np.linalg.inv(TRANSFORM)
    m[:2, 2] += [1600, 1800]
    out = np.empty((HEIGHT, WIDTH), np.uint16)
    for start in range(0, HEIGHT, 128):
        y, x = np.ogrid[start:start + 128, :WIDTH]
        u = m[0, 0] * x + m[0, 1] * y + m[0, 2]
        v = m[1, 0] * x + m[1, 1] * y + m[1, 2]
        i, j = u.astype(int), v.astype(int)
        a, b = u - i, v - j
        top = (1 - a) * elevation[j, i] + a * elevation[j, i + 1]
        bottom = (1 - a) * elevation[j + 1, i] + a * elevation[j + 1, i + 1]
        out[start:start+128] = np.rint((1 - b) * top + b * bottom)
    Image.fromarray(out).save("oahu-height.png")


if __name__ == "__main__":
    main()
