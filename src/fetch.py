"""Fetch originals into ignored storage and check each digest."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

def main():
    cache=Path('cache')
    cache.mkdir(exist_ok=True)
    for name,item in json.loads(Path('sources.json').read_text()).items():
        path=cache/name
        if not path.exists():
            print('Downloading',name,flush=True)
            if name=='east.webm':
                subprocess.run([sys.executable,'src/coast.py'],check=True)
            else:
                subprocess.run(['curl','-fLsS','--retry','3',item['url'],'-o',str(path)+'.part'],check=True)
                Path(str(path)+'.part').replace(path)
        with path.open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=item['sha256']:
                raise ValueError(f'Check the source and remove the mismatched file {path} before retrying')
    subprocess.run([sys.executable,str(Path('src/terrain.py').resolve())],cwd=cache,check=True)

if __name__=='__main__':
    main()
