"""Free, bounded, robots-aware public capture. No API, cookies, credentials or rank inference."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib import request, error, robotparser
from urllib.parse import urlparse, urljoin
import hashlib, json
from seo_common import Page, BASE, ROUTES
from seo_history import append
ROOT=Path(__file__).resolve().parents[1]
UA='SofianePortfolioAudit/1.0'
LIMIT=2_000_000
TOPICS=['ansible','terraform','proxmox','crowdsec','wireguard','prometheus','grafana','radius','802.1x','wazuh','snort','intune','entra id','microsoft 365','powershell','zabbix','glpi','active directory','cisco','vpn']

def fetch(url):
    req=request.Request(url,headers={'User-Agent':UA,'Accept':'text/html,application/xml,text/plain'})
    with request.urlopen(req,timeout=25) as response:
        if urlparse(response.url).hostname != urlparse(url).hostname: raise ValueError('Cross-host redirect declined')
        content_type=response.headers.get_content_type()
        if content_type not in {'text/html','text/plain','application/xml','text/xml'}: raise ValueError('Non-HTML/text document skipped: '+content_type)
        raw=response.read(LIMIT+1)
        if len(raw)>LIMIT: raise ValueError('Capture too large')
        return {'url':url,'final_url':response.url,'status':response.status,'sha256':hashlib.sha256(raw).hexdigest(),'text':raw.decode(response.headers.get_content_charset() or 'utf-8',errors='replace')}

def capture_site(base):
    result={'site':base,'captured_at':datetime.now(timezone.utc).isoformat(),'pages':[],'errors':[], 'rankings':None,'backlinks':None,'best_performing_page':None}
    rp=robotparser.RobotFileParser();robots_url=urljoin(base,'/robots.txt')
    try:
        robots=fetch(robots_url);rp.parse(robots['text'].splitlines());result['robots']={k:v for k,v in robots.items() if k!='text'}
    except error.HTTPError as e:
        if e.code==404:rp.parse([]);result['robots']={'url':robots_url,'status':404}
        else:result['errors'].append('robots unavailable: '+str(e));return result
    except Exception as e:result['errors'].append('robots unavailable: '+str(e));return result
    def grab(url):
        if not rp.can_fetch(UA,url):raise ValueError('Disallowed by robots.txt')
        raw=fetch(url);page=Page(raw.pop('text'))
        raw.update({'title':page.title,'canonical':page.canonical,'topics_observed':[t for t in TOPICS if t in page.visible_text.casefold()],'links':page.absolute_links(url)[:250]})
        return raw
    try:
        home=grab(base);result['pages'].append(home)
        candidates=[]
        for link in home['links']:
            u=urlparse(link)
            if u.hostname!=urlparse(base).hostname or u.query or u.fragment or link.rstrip('/')==base.rstrip('/'):continue
            if any(u.path.lower().endswith(s) for s in ['.pdf','.png','.jpg','.zip','.webp','.svg','.docx','.doc','.pptx','.xlsx']):continue
            score=sum(term in u.path.lower() for term in ['projet','project','documentation','atelier','realisation','competence'])
            if score:candidates.append((-score,link))
        for _,url in sorted(candidates)[:2]:
            try:child=grab(url);child['title']=None;result['pages'].append(child)
            except Exception as e:result['errors'].append(url+': '+str(e))
    except Exception as e:result['errors'].append(str(e))
    return result

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--competitors',action='store_true');args=parser.parse_args()
    config=json.loads((ROOT/'data/seo/monitoring.json').read_text())
    urls=config['competitors'] if args.competitors else [BASE]
    with ThreadPoolExecutor(max_workers=5) as pool:
        for result in pool.map(capture_site,urls):
            dest=append(ROOT/'data/history','public-content-capture',result)
            print(result['site'],len(result['pages']),'pages;',len(result['errors']),'errors;',dest.name)
