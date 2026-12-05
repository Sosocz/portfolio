"""Append-only observations. Hash-chain detects edits; no SEO numbers are inferred."""
from pathlib import Path
from datetime import datetime, timezone
import fcntl, hashlib, json, os, uuid

FORBIDDEN = {'api_key','apikey','token','authorization','password','secret','access_token','refresh_token'}
def canonical(value): return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def reject_secrets(value):
    if isinstance(value,dict):
        if any(str(k).lower() in FORBIDDEN for k in value): raise ValueError('Credential fields cannot be archived')
        for v in value.values(): reject_secrets(v)
    elif isinstance(value,list):
        for v in value: reject_secrets(v)
def verify(folder):
    previous=None; count=0
    for p in sorted(Path(folder).glob('*.json')):
        event=json.loads(p.read_text()); digest=event.pop('sha256')
        if event['previous_sha256'] != previous or hashlib.sha256(canonical(event)).hexdigest()!=digest:
            raise ValueError('History modified or reordered: '+p.name)
        previous=digest; count+=1
    return count,previous

def append(folder,kind,payload):
    reject_secrets(payload); folder=Path(folder);folder.mkdir(parents=True,exist_ok=True)
    with (folder/'.append.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        count,previous=verify(folder)
        event={'sequence':count+1,'captured_at':datetime.now(timezone.utc).isoformat(),'kind':kind,'previous_sha256':previous,'payload':payload}
        event['sha256']=hashlib.sha256(canonical(event)).hexdigest()
        dest=folder/f'{count+1:08d}-{uuid.uuid4().hex}.json'
        with dest.open('x') as out: json.dump(event,out,ensure_ascii=False,indent=2);out.write('\n');out.flush();os.fsync(out.fileno())
        return dest

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('folder');p.add_argument('--import-json');p.add_argument('--kind',default='manual-import');a=p.parse_args()
    if a.import_json: print(append(a.folder,a.kind,json.loads(Path(a.import_json).read_text())))
    else: print('History verified:',verify(a.folder)[0],'snapshots')
