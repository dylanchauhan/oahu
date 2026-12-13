"""Positions and targets use hundredths of the local survey, altitude in metres."""
import numpy as np
from engine.world import extent
# Each row is a cubic Bezier control. Lens values are cotangent of horizontal half field.
tour=[
('kualoa',10,0,[(53,34,140,40,40,215,1.4,0),(50,34,79,38,41,120,1.15,-7),(47,39,107,36,47,210,1.1,5),(44,42,260,33,47,320,1.32,0)]),
('kualoa',11,1,[(42,41,400,56,46,570,1.4,2),(48,41,600,61,48,635,1.12,-8),(54,43,965,69,55,310,1.05,5),(61,49,840,72,61,5,1.28,0)]),
('kualoa',9,0,[(80,66,182,70,59,35,1.55,0),(76,65,101,69,55,82,1.3,6),(72,61,88,62,49,140,1.15,-4),(70,55,245,57,44,220,1.36,0)]),
('bay',10,0,[(58,69,260,49,57,38,1.45,0),(55,64,198,48,56,7,1.27,-8),(51,60,85,48,56,15,1.05,4),(48,58,109,51,55,19,1.26,0)]),
('city',10,1,[(51,61,113,60,63,66,1.45,-2),(54,61,78,62,64,72,1.18,5),(57,63,103,60,60,71,1.16,3),(59,64,159,57,60,50,1.25,0)]),
('city',11,1,[(59.9,60.8,163,57,62,74,1.26,0),(59,61,178,55,60,67,1.12,-5),(57,59,355,50,57,49,1.05,6),(53,57,626,40,51,20,1.37,0)]),
('island',12,0,[(73,100,10400,66,78,0,1.39,0),(83,105,33300,51,56,0,1.2,-5),(51,115,70500,49,50,0,1.15,3),(32,101,61300,49,49,0,1.16,0)]),
('north',8,0,[(54,46,175,60,49,5,1.33,0),(56,48,93,60,51,0,1.12,6),(55,51,53,53,54,0,1.12,2),(52,54,58,48,58,0,1.3,0)]),
('haleiwa',6,1,[(55,65,88,56,51,20,1.22,0),(55,61,80,55,48,12,1.1,-4),(54,55,90,50,44,0,1.07,3),(52,49,130,44,36,0,1.2,0)]),
('kualoa',8,2,[(80,57,110,66,54,121,1.5,-2),(77,59,98,63,52,166,1.24,4),(73,65,300,59,50,243,1.13,3),(70,71,534,51,48,220,1.24,0)])]
skies=['kloofendal_48d_partly_cloudy_puresky','kloppenheim_06_puresky','the_sky_is_on_fire']
def setup(i):
    name,beats,sky,keys=tour[i]
    span=extent(name)
    def xyz(u,v,y):
        x,z=(np.array([u,v])*.01-.5)*span
        return np.array([x,y,z])
    sun=np.array([[.67,.49,-.32],[-.65,.34,.62],[-.84,.125,-.51]][sky])
    sun/=np.linalg.norm(sun)
    def unit(v):return v/np.linalg.norm(v)
    from pathlib import Path
    path=Path("cache/rail.csv")
    rail=None
    if path.exists() and name!='island':
        table=np.loadtxt(path,delimiter=',')
        rail=table[table[:,0]==i,2:]
        assert rail.shape==(beats*36,8) and np.isfinite(rail).all()
    def pose(t):
        a=1-t
        x,z,y,u,v,h,lens,bank=np.array([a**3,3*t*a*a,3*t*t*a,t**3])@keys
        eye=xyz(x,z,y)
        front=unit(xyz(u,v,h)-eye)
        if rail is not None:
            frame=rail[min(round(t*len(rail)),len(rail)-1)]
            eye=frame[:3]
            front=unit(frame[3:6]-eye)
            lens,bank=frame[6:]
        right=unit(np.cross(front,[0,1,0]))
        angle=np.radians(bank)
        right=right*np.cos(angle)+np.cross(right,front)*np.sin(angle)
        return eye,front,right,lens
    eye,d,_,_=pose(.55)
    birds=eye+d*125-np.array([22,1,0])
    def params(t,grid):
        pos,d,r,lens=pose(t)
        sec=t*beats*.6
        fade=min(1,sec/.48 if i==0 else 1,(beats*.6-sec)/1.1 if i==9 else 1)
        return np.array([*pos,sec,*d,lens,*r,0,*np.cross(r,d),t,*span,grid,
            ['island','kualoa','bay','city','north','haleiwa'].index(name),
            *sun,[0,.31,.92][sky],[.57,.595,.635][sky],960000 if i==6 else 7300,1.,fade,
            *birds,0 if i==6 else 1.32,*xyz(54.6,53.4,0),int(i==7),1,.23,0,0],'f')
    return sun,params
