"""Export cubic camera controls in geographic coordinates for Unity."""
import json
from engine.tour import tour
from engine.geography import regions
from pathlib import Path
with Path('cache/controls.csv').open('w') as out:
 for shot,(name,beats,sky,keys) in enumerate(tour):
    if name=='island':continue
    lon,lat,width=regions[name]
    for x,z,y,u,v,h,lens,bank in keys:
        print(shot,beats*36,lon,lat,lon+width*(x/100-.5),lat-width*(z/100-.5),y,
              lon+width*(u/100-.5),lat-width*(v/100-.5),h,lens,bank,sep=',',file=out)
