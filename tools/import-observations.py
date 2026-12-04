"""Import real exported evidence, deduplicate locally and append immutable records.

Input: JSON {source_url, observed_at, records:[...]}; optional evidence file hashes
can accompany records. No API credentials, uploads or paid network requests.
"""
import argparse,hashlib,json
from pathlib import Path
from urllib.parse import urlparse
from seo_history import append,reject_secrets
from seo_providers import Cache,ProviderRegistry
ROOT=Path(__file__).resolve().parents[1]

def ingest(source,kind,history,cache_dir):
    data=ProviderRegistry().read('manual-json',source);reject_secrets(data)
    source_url=urlparse(data['source_url'])
    if source_url.scheme!='https' or source_url.username or source_url.password or source_url.query:
        raise ValueError('Use a clean public HTTPS provenance URL, never a credential-bearing export URL')
    from datetime import datetime
    datetime.fromisoformat(data['observed_at'].replace('Z','+00:00'))
    required={
      'rankings':['owner','keyword','position','position_metric','engine','country','device','period'],
      'backlinks':['owner','referring_domain','referring_page','target_url','period','index'],
      'ai-citations':['prompt','model','model_version','country','response_file','cited_url']}
    if kind not in required:raise ValueError('Unknown observation kind')
    rows=data.get('records')
    if not isinstance(rows,list) or not rows:raise ValueError('An actual, non-empty records array is required')
    for row in rows:
        if any(field not in row for field in required[kind]):raise ValueError('Missing observation fields')
        if kind=='rankings':
            value=row['position']
            if value is not None and (isinstance(value,bool) or not isinstance(value,(int,float)) or value<1):raise ValueError('position must be positive or null (unknown)')
            if row['engine'] not in ['google','bing']:raise ValueError('Unsupported engine')
        if kind=='ai-citations':
            evidence=Path(row['response_file'])
            if not evidence.is_file():raise ValueError('Retain the actual answer before importing a citation')
            row['response_sha256']=hashlib.sha256(evidence.read_bytes()).hexdigest()
            row['status']='cited' if row['cited_url'] else 'not_observed_in_this_answer'
    cache=Cache(cache_dir);query={'kind':kind,'source_url':data['source_url'],'records':data['records']};period=data['observed_at']
    if cache.get('manual-json',query,period) is not None:return 'Already archived; duplicate skipped'
    dest=append(history,kind,data)
    cache.put('manual-json',query,period,{'history_file':dest.name})
    return str(dest)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('--kind',required=True,choices=['rankings','backlinks','ai-citations']);p.add_argument('--history',default=str(ROOT/'data/history'));p.add_argument('--cache',default=str(ROOT/'data/cache'));a=p.parse_args();print(ingest(a.source,a.kind,a.history,a.cache))
