"""Fetch only the footage in the field cut, verifying each publisher file."""
from pathlib import Path
from hashlib import file_digest
import json, subprocess
from src.field import base

def main():
    base.mkdir(parents=True,exist_ok=True)
    for key, item in json.loads(Path('data/footage.json').read_text()).items():
        dest=base/(key+'.mp4')
        if not dest.exists():
            tmp=dest.with_suffix('.download')
            subprocess.run(['curl','-fsSL','--retry','3',item['url'],'-o',str(tmp)],check=True)
        else:
            tmp=dest
        with tmp.open('rb') as f:
            if file_digest(f,'sha256').hexdigest()!=item['sha256']:
                raise ValueError('Unexpected asset at '+item['page'])
        if tmp!=dest:tmp.replace(dest)
        print(key,item['author'],flush=True)
if __name__=='__main__':main()
