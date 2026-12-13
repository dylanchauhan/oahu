"""Download survey inputs and CC0 environment lighting, then compile the renderer."""
import os
import subprocess
from pathlib import Path
from engine import geography
from engine.tour import skies
from src import terrain

def main():
    geography.main()
    for name in skies:
        url='https://dl.polyhaven.org/file/ph-assets/HDRIs/extra/Tonemapped%20JPG/'+name+'.jpg'
        geography.fetch(url,name+'.jpg')
    geography.fetch(terrain.LANDSAT,'landsat.jpg')
    for tile in ['N21W158.hgt.gz','N21W159.hgt.gz']:
        geography.fetch(terrain.SKADI+tile,tile)
    root=Path.cwd()
    try:
        os.chdir('cache')
        terrain.main()
    finally:
        os.chdir(root)
    subprocess.run(['clang++','-std=c++17','-O3','-fobjc-arc','-framework','Foundation',
                    '-framework','Metal','engine/draw.mm','-o','cache/draw'],check=True)
    subprocess.run(['cache/draw','check'],check=True)

if __name__=='__main__':
    main()
