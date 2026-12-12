"""Select a byte range of the original VP9 stream without recompression."""
from pathlib import Path
import subprocess

def cut(head, tail):
    cluster = bytes.fromhex('1f43b675')
    Path('cache/east.webm').write_bytes(head[:head.index(cluster)] + tail[tail.index(cluster):])

url = 'https://upload.wikimedia.org/wikipedia/commons/9/9c/Oahu,_Hawaii_drone_4K.webm'
if __name__ == '__main__':
    def part(r):
        return subprocess.check_output(['curl','-fsSL','--retry','3','-r',r,url])
    cut(part('0-65535'),part('155000000-210000000'))
