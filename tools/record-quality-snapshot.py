"""Append measured CI reports; missing Lighthouse outputs remain explicitly unknown."""
from pathlib import Path
import json,os,subprocess
from seo_history import append
root=Path(__file__).resolve().parents[1]
payload={'source_commit':os.environ.get('GITHUB_SHA') or subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'working_tree_dirty':bool(subprocess.check_output(['git','status','--porcelain'],text=True).strip()),'run_url':None,'reports':[],'google_positions':None,'bing_positions':None,'ai_citations':None}
if os.environ.get('GITHUB_RUN_ID'):payload['run_url']=f"https://github.com/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{os.environ['GITHUB_RUN_ID']}"
seen_lighthouse=set()
for path in sorted((root/'reports').rglob('*.json')):
    if 'private-capture-history' in path.parts: continue
    data=json.loads(path.read_text())
    is_lighthouse=isinstance(data,dict) and 'categories' in data
    if is_lighthouse or 'audit' in path.name or path.name=='gaps.json':
        if is_lighthouse:
            key=(data.get('requestedUrl'),data.get('fetchTime'),data.get('lighthouseVersion'))
            if key in seen_lighthouse: continue
            seen_lighthouse.add(key)
            data={'requestedUrl':data.get('requestedUrl'),'finalUrl':data.get('finalUrl'),'fetchTime':data.get('fetchTime'),'lighthouseVersion':data.get('lighthouseVersion'),'categories':{k:v.get('score') for k,v in data['categories'].items()},'runtimeError':data.get('runtimeError')}
        payload['reports'].append({'file':str(path.relative_to(root)),'result':data})
print(append(root/'data/history','quality-run',payload))
