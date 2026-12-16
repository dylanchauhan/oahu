import os,sys,struct,subprocess as sp,time
from engine.tour import *
from engine.world import *
ff=os.environ.get('FFMPEG')
if not ff:
    from imageio_ffmpeg import get_ffmpeg_exe
    ff=get_ffmpeg_exe()
Image.MAX_IMAGE_PIXELS=None
pilot='preview' in sys.argv
shots=[int(x) for x in sys.argv if x.isnumeric()] or list(range(len(tour)))
cinema='cinema' in sys.argv
if cinema:
    assert not pilot
    assert len(Path('cache/valley/parts.txt').read_text().splitlines())==12
    assert Path('cache/rail.csv').is_file() and Path('cache/canopy.png').is_file()
    shots=list(range(1,10))
if len(shots)>1 and 6 in shots:
    name,_,sky,keys=tour[6]
    tour[6]=(name,12,sky,keys)
w,h=(960,540) if pilot else (3840,2160)
grid=1024 if pilot else 1800
Path('release').mkdir(exist_ok=True)
args=[ff,'-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-s',f'{w}x{h}','-r','60','-i','-']
if pilot:args+=['-q:v','2','cache/p%03d.jpg']
else:args+=['-i','cache/score.wav','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','hevc_videotoolbox','-tag:v','hvc1','-b:v','56000k','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart','release/Oahu.mp4']
if cinema:
    grade='scale=out_color_matrix=bt709,format=yuv420p'
    graph=('[1:v]'+grade+',eq=contrast=1.07:saturation=1.15,fade=in:0:24,setsar=1,settb=1/60,setpts=N[a];'
           '[0:v]'+grade+',setsar=1,settb=1/60,setpts=N[b];[a][b]concat=n=2:v=1:a=0,setsar=1,fps=60[out]')
    args=args[:args.index('cache/score.wav')-1]+['-f','concat','-safe','0','-i','cache/valley/parts.txt','-i','cache/score.wav','-filter_complex',graph,'-map','[out]','-map','2:a']+args[args.index('-colorspace'):]
    args[-1]='release/Oahu-V3.mp4'
gpu=sp.Popen(['cache/draw'],stdin=sp.PIPE,stdout=sp.PIPE)
encoder=sp.Popen(args,stdin=gpu.stdout)
gpu.stdout.close()
def numbers(*x):gpu.stdin.write(struct.pack('<'+'i'*len(x),*x))
def array(a):gpu.stdin.write(np.ascontiguousarray(a).tobytes())
def texture(a):
    a=np.asarray(a)
    numbers(a.shape[1],a.shape[0],a.nbytes//a.shape[0]//a.shape[1])
    array(a)
numbers(w,h,len(shots))
leaf=Image.open(base/'canopy.png').convert('RGBA') if (base/'canopy.png').exists() else crowns()
for i in shots:
    print(time.ctime(),i,flush=True)
    name,beats,sky,_=tour[i]
    sun,camera=setup(i)
    ts=[.09,.51,.91] if pilot else np.arange(beats*36)/(beats*36)
    numbers(len(ts),grid)
    height=heightmap(name)
    ground=Image.open(base/('oahu.jpg' if name=='island' else name+'.jpg')).convert('RGBA')
    houses=addresses(name,height)
    grove=trees(name,height,ground)
    texture(height.astype('float16'))
    texture(ground)
    env=Image.open(base/(skies[sky]+'.jpg'))
    env.thumbnail((8192,4096))
    texture(env.convert('RGBA'))
    texture(shadow(height,sun,extent(name),houses))
    texture(leaf)
    numbers(len(houses));array(houses)
    numbers(len(grove));array(grove)
    for j,t in enumerate(ts):
        array(camera(t,grid))
        if j%60==0:gpu.stdin.flush()
    gpu.stdin.flush()
gpu.stdin.close()
if gpu.wait() or encoder.wait(): raise RuntimeError("Render failed")
print(time.ctime(),'done')
