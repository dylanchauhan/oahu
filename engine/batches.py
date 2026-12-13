"""Compact completed 4K frames in independently checked half-second groups."""
from pathlib import Path
from PIL import Image
import subprocess as sp, os, time
root=Path('cache/valley')
ff=os.environ['FFMPEG']
def run(*args):
    return sp.check_output([ff,'-nostdin','-v','error','-xerror',*map(str,args)])
for start in range(1,361,30):
    out=root/f'part{start:04d}.mp4'
    if out.exists():continue
    files=[root/f'uhd{i:04d}.jpg' for i in range(start,start+30)]
    while not files[-1].exists():time.sleep(3)
    time.sleep(2)
    for f in files:
        with Image.open(f) as img:
            assert img.size==(3840,2160)
            img.verify()
    tmp=root/'working.mp4'
    run('-y','-framerate',60,'-start_number',start,'-i',root/'uhd%04d.jpg','-frames:v',30,
        '-vf','scale=out_color_matrix=bt709,format=yuv420p','-c:v','hevc_videotoolbox','-tag:v','hvc1','-b:v','125M',tmp)
    check=run('-i',tmp,'-f','framecrc','-')
    assert b'#dimensions 0: 3840x2160' in check and sum(l.startswith(b'0,') for l in check.splitlines())==30
    tmp.replace(out)
    print(out,flush=True)
    for f in files:f.unlink()
(root/'parts.txt').write_text(''.join(f"file '{p.name}'\n" for p in sorted(root.glob('part*.mp4'))))
