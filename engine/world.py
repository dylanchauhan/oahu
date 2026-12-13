"""All local geometry is in metres, with +X east, +Y up and +Z south."""
from pathlib import Path
import json
import math
import numpy as np
import mapbox_earcut as earcut
from PIL import Image, ImageDraw, ImageFilter
from engine.geography import regions, base

def extent(name):
    if name=='island':
        return np.array([81500.,58214.])
    x,y,w=regions[name]
    return np.array([111320*w*math.cos(math.radians(y)),110720*w])

def heightmap(name):
    if name=='island':
        return np.asarray(Image.open(base/'oahu-height.png').resize((2048,2048)),np.float32)*1.75
    a=Image.open(base/(name+'.tif'))
    h=np.array(a)
    # The ImageServer omits blocks over water. Zero offsets are not elevations.
    tw=a.tag_v2[322]
    for i,addr in enumerate(a.tag_v2[324]):
        if addr==0:
            row,col=divmod(i,a.width//tw)
            h[row*tw:(row+1)*tw,col*tw:(col+1)*tw]=0
    h[~np.isfinite(h)|(h<0)|(h>1350)]=0
    return h*dict(kualoa=1.30,bay=1.18,north=1.1).get(name,1.)

def addresses(name,h):
    if name not in ['city','haleiwa']:return np.zeros((0,8),'f')
    cx,cy,w=regions[name]
    span=extent(name)
    parts=[]
    for path in sorted(base.glob(('waikiki' if name=='city' else 'town')+'_*.json')):
        for feature in json.load(path.open())['features']:
            p=feature['properties']
            seed=(p['objectid']*0.618034)%1
            g=feature.get('geometry')
            if not g:continue
            height=(p['gis_height'] or 0)*.3048
            if height<2.6:height=max(3.3,p['maxht_m'] or 3.6+seed*4)
            height=min(height,165)
            for poly in ([g['coordinates']] if g['type']=='Polygon' else g['coordinates']):
                v=(np.array(poly[0][:-1],float)[:,:2]-[cx,cy])*[1,-1]/w
                if len(v)<3 or np.max(abs(v))>.495:continue
                ix,iz=((v.mean(0)+.5)*2048).astype(int)
                y=max(h[iz,ix],1.45)
                v=(v*span).astype(np.float32)
                other=np.roll(v,-1,0)
                delta=other-v
                lengths=np.linalg.norm(delta,axis=1)
                a=np.zeros((len(v),4,8),np.float32)
                a[:,0,:2]=a[:,2,:2]=v
                a[:,1,:2]=a[:,3,:2]=other
                a[:,:2,2]=y-6
                a[:,2:,2]=y+height
                a[:,1::2,3]=lengths[:,None]
                a[:,:,4]=seed
                a[:,:,5]=height
                a[:,:,6]=y
                a[:,:,7]=float('HYATT REGENCY' in str(p['structurename']))
                parts.append(a[lengths>.025][:,[0,1,2,2,1,3]].reshape(-1,8))
                roof=a[:,2].copy()
                roof[:,3]=-1
                parts.append(roof[earcut.triangulate_float32(v,np.array([len(v)],np.uint32))])
    return np.concatenate(parts).astype('f')

def trees(name,h,tex):
    """Stratified canopy points rooted only in the vegetated parts of the survey."""
    if name=='island':return np.zeros((0,4),'f')
    span=extent(name)
    rng=np.random.default_rng(87)
    rgb=np.asarray(tex.resize((1536,1536)),np.float32)
    r,g,b=rgb[:,:,:3].transpose(2,0,1)
    row,col=np.where((g>r*1.035)&(g>b*1.015)&(g>26)&(g<152))
    u=(col+rng.random(len(col)))/1536
    v=(row+rng.random(len(row)))/1536
    alt=h[(v*2048).astype(int),(u*2048).astype(int)]
    use=(alt>1.25)&(rng.random(len(col))<(.58 if name=='kualoa' else .46))
    w=rng.uniform(1.35,4.55,len(u))*np.clip(1.3-alt*.0015,.55,1)
    return np.column_stack(((u-.5)*span[0],alt,(v-.5)*span[1],w))[use].astype('f')

def crowns():
    """Bake four irregular crown silhouettes from overlapping leaf clusters."""
    rng=np.random.default_rng(34)
    sheet=Image.new('RGBA',(1024,256))
    for k in range(4):
        d=ImageDraw.Draw(sheet)
        for j in range(137):
            a=rng.random()*6.283
            r=rng.random()**.78
            x,y=np.sin(a)*r,np.cos(a)*r
            bright=.46-.23*y-.12*x+.25*math.sqrt(1-r*r)+rng.uniform(-.14,.13)
            for i in range(48):
                u,v=rng.normal(0,9,2)
                l=max(20,min(250,int(255*bright-4*v+rng.uniform(-30,30))))
                xx=k*256+128+x*101+u
                yy=128+y*100+v
                d.ellipse((xx-3,yy-2,xx+3,yy+2),(l,l,l,255))
    return sheet

def shadow(h,sun,span,buildings):
    """Sweep a directional horizon in elevation space and soften its penumbra."""
    top=Image.fromarray(h.copy())
    if len(buildings):
        d=ImageDraw.Draw(top)
        roofs=buildings[buildings[:,3]<0].reshape(-1,3,8)
        for face in roofs[np.argsort(roofs[:,0,2])]:
            d.polygon(((face[:,:2]/span+.5)*2048).flatten().tolist(),float(face[0,2]))
    top=np.array(top)
    ray=np.array([sun[0],sun[2]])/span*2048
    scale=np.linalg.norm(ray)
    shade=np.zeros_like(h)
    for n in np.unique(np.geomspace(1,440,56).astype(int)):
        dx,dz=np.rint(ray*n/scale).astype(int)
        diff=np.roll(top,(-dz,-dx),(0,1))-h-n*sun[1]/scale
        if dx>0: diff[:,-dx:]=0
        if dx<0: diff[:,:-dx]=0
        if dz>0: diff[-dz:]=0
        if dz<0: diff[:-dz]=0
        np.maximum(shade,diff/(3+n*.18),out=shade)
    return Image.fromarray((np.clip(shade,0,1)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(.85))
