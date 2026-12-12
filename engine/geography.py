"""Download ground maps only. No camera views are downloaded."""
import concurrent.futures as futures
import json
from pathlib import Path
from subprocess import run
from urllib.parse import urlencode

# lon, lat and width in degrees. The renderer scales longitude by cos(latitude).
regions = dict(kualoa=(-157.852,21.520,.092), bay=(-157.695,21.276,.062),
               city=(-157.835,21.290,.117), north=(-158.087,21.629,.116),
               haleiwa=(-158.108,21.596,.056))
base = Path("cache")
surface = 'https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/exportImage'
imagery = 'https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer/export'
buildings = 'https://services.arcgis.com/tNJpAOha4mODLkXz/ArcGIS/rest/services/Structures_Facilities/FeatureServer/0/query'

def fetch(url, name):
    path=base/name
    if not path.is_file():
        tmp=path.with_suffix('.part'+path.suffix)
        run(['curl','-fsSL','--retry','3','--max-time','150',url,'-o',str(tmp)],check=True)
        if tmp.stat().st_size<1200 and name.endswith(('jpg','tif')):
            raise ValueError(tmp.read_bytes()[:200])
        tmp.replace(path)
    return path

def region(job):
    name, dem = job
    x,y,d=regions[name]
    b=','.join(f'{t:.7f}' for t in (x-d/2,y-d/2,x+d/2,y+d/2))
    n=2048 if dem else 4096
    u=(surface if dem else imagery)+f'?bbox={b}&bboxSR=4326&imageSR=4326&size={n},{n}'
    u+=('&format=tiff&pixelType=F32&interpolation=RSP_BilinearInterpolation' if dem else '&format=jpg&compressionQuality=95')+'&f=image'
    print(fetch(u,name+('.tif' if dem else '.jpg')),flush=True)

def district(box,prefix):
    # Request geometry, height, and structure labels only.
    for page in range(40):
        q=dict(geometry=box,geometryType='esriGeometryEnvelope',inSR=4326,outSR=4326,
               outFields='objectid,structurename,gis_height,maxht_m,nga_height',f='geojson',
               orderByFields='objectid',geometryPrecision=7,resultOffset=1000*page,resultRecordCount=1000)
        file=fetch(buildings+'?'+urlencode(q),f'{prefix}_{page:02d}.json')
        obj=json.loads(file.read_bytes())
        print(file,len(obj['features']),flush=True)
        if not obj.get('properties',{}).get('exceededTransferLimit') and len(obj['features'])<1000:break

def main():
    base.mkdir(exist_ok=True)
    with futures.ThreadPoolExecutor(4) as pool:
        jobs=[pool.submit(district,'-157.872,21.261,-157.811,21.314','waikiki'),
              pool.submit(district,'-158.115,21.581,-158.097,21.600','town')]
        jobs += [pool.submit(region,(k,v)) for k in regions for v in (False,True)]
        for task in jobs: task.result()

if __name__=='__main__': main()
