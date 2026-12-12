"""Run from the root of the checkout."""
import os,sys,subprocess as sp
from pathlib import Path
from src.shots import shots,frames
from src.letters import card
ff=os.getenv('FFMPEG')
if not ff:
    import imageio_ffmpeg
    ff=imageio_ffmpeg.get_ffmpeg_exe()
base=[ff,'-y','-nostdin','-v','error']
cache=Path('cache')
cache.mkdir(exist_ok=True)

def render(shot):
    name,beats,file,start,h,t=shot
    n=beats*36
    dest=cache/(name+'.mov')
    print('Rendering',name,n,flush=True)
    src=cache/file
    proc=None
    inp=[]
    f='settb=1/60,setpts=N'
    if file.endswith('jpg'):
        from src.surface import camera
        proc=camera(name,src,n)
        inp=['-f','rawvideo','-pix_fmt','bgra','-s','3840x2160','-r','60','-i','-']
    else:
        inp=['-i',str(src)]
        if start: f='trim=start='+str(start)+','+f
        if file=='valley.mp4': f+=',crop=3840:2160'
        if file=='haleiwa.webm':
            # Use the native 24 fps action, with additional frames at delivery rate.
            f='trim=start='+str(start)+',setpts=PTS-STARTPTS,fps=60,scale=3840:2160:flags=lanczos'
            f+=',eq=gamma=1.15:saturation=1.25'
        elif name=='jump':
            f+=",crop=3520:1980:160:'165-156*sin(PI*n/216)',scale=3840:2160"
        elif name=='ocean':
            f+=",crop=3360:1890:'480*n/144':130,scale=3840:2160"
        f+=',eq=contrast=1.035:saturation=1.12:brightness=0.008'
    if name=='kualoa': f+=',fade=in:n=36'
    if name=='dusk': f+=',fade=out:s=222:n=65'
    f+=',format=yuv420p,setsar=1'
    if t:
        card(name,h,t)
        inp+=['-loop','1','-framerate','60','-i','cache/'+name+'.png']
        y=790 if name=='kualoa' else 1470
        f+=f'[v];[1:v]format=rgba,fade=in:s=12:n=29:alpha=1,fade=out:s={n-38}:n=28:alpha=1[txt];[v][txt]overlay=0:{y}'
    args=base+inp+['-filter_complex','[0:v]'+f,'-an','-frames:v',str(n),'-r','60','-c:v','hevc_videotoolbox','-b:v','35000k','-tag:v','hvc1','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-video_track_timescale','60000',str(dest)]
    sp.run(args,stdin=proc.stdout if proc else None,check=True)
    if proc and proc.wait(): raise RuntimeError(name)
    count=sp.check_output(base+['-i',str(dest),'-map','0:v','-c','copy','-f','framecrc','-'])
    if sum(line.startswith(b'0,') for line in count.splitlines())!=n: raise ValueError('Short shot '+name)

if __name__=='__main__':
    for s in shots:
        if s[0] in sys.argv or ('motion' in sys.argv and not s[2].endswith('jpg')) or ('surface' in sys.argv and s[2].endswith('jpg')):
            render(s)

def finish():
    release=Path('release')
    release.mkdir(exist_ok=True)
    (cache/'edit.txt').write_text(''.join(f"file '{s[0]}.mov'\n" for s in shots))
    dest=release/'Kualoa-Ranch.mp4'
    sp.run(base+['-f','concat','-safe','0','-i','cache/edit.txt','-i','cache/score.wav',
               '-map','0:v','-map','1:a','-c:v','copy','-tag:v','hvc1','-c:a','aac','-b:a','256k',
               '-metadata','title=Kualoa Ranch | Oʻahu','-metadata','comment=Image credits https://github.com/dylanchauhan/kualoaranch/blob/main/docs/sources.md',
               '-movflags','+faststart',str(dest)],check=True)
    packets=sp.check_output(base+['-i',str(dest),'-map','0:v','-c','copy','-f','framecrc','-'])
    assert sum(x.startswith(b'0,') for x in packets.splitlines())==frames
    print(dest,frames,'frames')
    offset=0
    for name,b,*_ in shots:
        if name in ['ridge','jump','hyatt','city','island','surf','ice','dusk']:
            sp.run(base+['-ss',str(offset+b*.33),'-i',str(dest),'-frames:v','1','-vf','scale=1440:810','-q:v','2','docs/'+name+'.jpg'],check=True)
        offset+=b*.6

if __name__=='__main__' and 'finish' in sys.argv:
    finish()
