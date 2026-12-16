"""Frame-accurate 4K conform. Each captured or rendered frame is used once."""
from pathlib import Path
import os, subprocess as sp, time, sys

# Source id, in point in seconds, 100 BPM beats, exposure, contrast, saturation
CUT = [
    (12628488, 1.4, 6, .014, 1.12, 1.23),
    (17047303, 1.5, 4, .012, 1.01, .87),
    (2766950, 5, 4, .007, 1.01, .77),
    (18377034, 1, 9, .025, 1.02, 1.1),
    (17185535, .8, 6, .008, 1.015, .94),
    (4328537, 4, 4, .014, 1.08, .96),
    (26317752, 7, 5, .034, 1.10, 1.31),
    (17486815, 11, 5, .002, 1.02, .90),
    (4328782, 1, 4, .009, 1.03, .94),
    (4612067, .25, 4, .012, 1.03, .95),
    (7498577, 7.6, 6, .003, 1.03, .95),
    (4328787, .2, 5, .011, 1.03, 1.08),
    (12628495, 2, 5, .01, 1.10, 1.12),
    ('island', 0, 11, 0, 1, 1),
    (4612082, 3, 5, .002, 1, .98),
    (15456590, .12, 4, .003, 1.01, .95),
    (4782220, .15, 8, .004, 1.01, 1.02),
]
assert sum(c[2] for c in CUT)==95
base=Path(os.getenv('FIELD_INPUTS','cache/field'))
ff=os.getenv('FFMPEG','ffmpeg')
out=Path('release/field')
out.mkdir(parents=True,exist_ok=True)
def run(*a):
    return sp.check_output([ff,'-nostdin','-hide_banner','-v','error','-xerror','-y',*map(str,a)])
def conform(j):
    source,start,beats,brightness,contrast,saturation=CUT[j]
    n=beats*36
    f=base/f'{source}.mp4'
    part=out/f'{j:02d}.mp4'
    print(time.ctime(),j,source,n,flush=True)
    filters=['crop=3840:2160','setsar=1','settb=1/60','setpts=N',
             f'eq=brightness={brightness}:contrast={contrast}:saturation={saturation}:gamma={1.10 if j in (0,3,6) else 1.02}',
             'unsharp=5:5:0.24:3:3:0','format=yuv420p']
    if j==0: filters.append('fade=in:0:30')
    if j==len(CUT)-1:filters.append(f'fade=out:{n-60}:60')
    run('-hwaccel','videotoolbox','-ss',start,'-i',f,'-an','-vf',','.join(filters),
        '-frames:v',n,'-r',60,'-fps_mode','cfr','-c:v','hevc_videotoolbox',
        '-tag:v','hvc1','-b:v','56M','-colorspace','bt709','-color_primaries','bt709',
        '-color_trc','bt709','-video_track_timescale',60000,part)
    rows=run('-i',part,'-map','0:v','-c','copy','-f','framecrc','-').splitlines()
    assert sum(x.startswith(b'0,') for x in rows)==n and b'#dimensions 0: 3840x2160' in rows,part

def finish():
    table=out/'cut.txt'
    table.write_text(''.join(f"file '{i:02d}.mp4'\n" for i in range(len(CUT))))
    run('-f','concat','-safe',0,'-i',table,'-i','cache/score.wav','-map','0:v','-map','1:a',
        '-c:v','copy','-tag:v','hvc1','-c:a','aac','-b:a','256k','-movflags','+faststart',
        'release/Oahu-V4.mp4')
if __name__=='__main__':
    if len(sys.argv)==1:
        for j in range(len(CUT)): conform(j)
        finish()
    else:
        for action in sys.argv[1:]:
            if action=='finish':finish()
            else:conform(int(action))
