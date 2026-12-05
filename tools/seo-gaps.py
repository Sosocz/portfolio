"""Compare only imported observations, never infer rankings from page text."""
import argparse,json
from pathlib import Path

def gaps(data):
    result={'limitations':['No absence inferred outside the imported observation scope.','A ranking export is not a complete keyword universe.'],'keyword_gaps':None,'backlink_gaps':None}
    keywords=data.get('keywords');links=data.get('backlinks')
    if keywords is not None and not any(r.get('owner')=='sofiane' for r in keywords) and 'sofiane' not in data.get('owners_observed',[]):
        keywords=None;result['limitations'].append('Own keyword observation missing; gap calculation withheld.')
    if links is not None and not any(r.get('owner')=='sofiane' for r in links) and 'sofiane' not in data.get('owners_observed',[]):
        links=None;result['limitations'].append('Own backlink observation missing; gap calculation withheld.')
    if keywords is not None:
        # Same engine, country, device, date window and source are required.
        scopes={(r['engine'],r['country'],r['device'],r['period'],r['source_url'],r['position_metric']) for r in keywords}
        if len(scopes)>1: raise ValueError('Keyword exports must use identical observation scopes')
        own={r['keyword'].casefold() for r in keywords if r['owner']=='sofiane' and r['position'] is not None}
        result['keyword_gaps']=[r for r in keywords if r['owner']!='sofiane' and r['position'] is not None and r['keyword'].casefold() not in own]
    if links is not None:
        scopes={(r['period'],r['source_url'],r['index']) for r in links}
        if len(scopes)>1: raise ValueError('Backlink exports must use the same source, index and period')
        own={r['referring_domain'].lower() for r in links if r['owner']=='sofiane'}
        result['backlink_gaps']=[r for r in links if r['owner']!='sofiane' and r['referring_domain'].lower() not in own and r.get('referring_page') and r.get('target_url')]
    result['status']='not_measured' if keywords is None and links is None else 'imported_partial_observations'
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('--output');a=p.parse_args();value=gaps(json.loads(Path(a.input).read_text()));s=json.dumps(value,ensure_ascii=False,indent=2)+'\n'
    if a.output:
        with Path(a.output).open('x') as f:f.write(s)
    else:print(s)
