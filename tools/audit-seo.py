"""Audit source or built pages. JSON report and failing exit on structural errors."""
from pathlib import Path
import argparse, hashlib, json, sys, xml.etree.ElementTree as ET
from seo_common import BASE, ROUTES, Page
ROOT = Path(__file__).resolve().parents[1]

def audit(root):
    errors=[]; pages=[]; descriptions=[]
    for candidate in root.rglob('index.html'):
        route=candidate.parent.relative_to(root).as_posix()
        route='' if route=='.' else route+'/'
        robot=','.join(Page(candidate.read_text()).meta.get('robots',[]))
        if 'noindex' not in robot and route not in ROUTES: errors.append('New indexable route needs sitemap/provenance/Lighthouse coverage: '+route)
    provenance=json.loads((ROOT/'data/seo/schema-sources.json').read_text())['pages']
    for route in ROUTES:
        p=Page((root/route/'index.html').read_text()); issues=[]
        expected=BASE+route
        if p.canonical != [expected]: issues.append('canonical missing, duplicated or wrong')
        if not p.title.strip(): issues.append('missing title')
        if not p.lang.startswith('fr'): issues.append('missing French lang')
        for name in ['description','robots','viewport','og:title','og:description','og:url','og:image','twitter:card']:
            if len(p.meta.get(name,[])) != 1 or not p.meta[name][0]: issues.append('missing/duplicate '+name)
        if p.meta.get('og:url') != [expected]: issues.append('og:url mismatch')
        if 'noindex' in ','.join(p.meta.get('robots',[])): issues.append('sitemap page is noindex')
        if sum(n==1 for n,t in p.headings) != 1: issues.append('expected exactly one H1')
        previous=0
        for n,t in p.headings:
            if not t.strip(): issues.append('empty heading')
            if previous and n>previous+1: issues.append(f'heading jump H{previous}->H{n}')
            previous=n
        if len(p.schemas)!=1: issues.append('expected one JSON-LD graph')
        else:
            try:
                data=json.loads(p.schemas[0]); graph=data['@graph']
                if data['@context']!='https://schema.org': issues.append('invalid schema context')
                node=next(x for x in graph if x.get('@id')==expected+'#webpage')
                if node['url']!=expected or node['name']!=p.title: issues.append('schema metadata mismatch')
                if node.get('description')!=p.meta['description'][0]: issues.append('schema description mismatch')
                digest=hashlib.sha256(p.schemas[0].encode()).hexdigest()
                if provenance[route or '/']['schema_sha256'] != digest: issues.append('schema changed without provenance review')
            except (ValueError, KeyError, StopIteration, TypeError) as e: issues.append('invalid JSON-LD: '+str(e))
        descriptions.extend(p.meta.get('description',[]))
        pages.append({'url':expected,'title':p.title,'headings':p.headings,'errors':issues})
        errors.extend(expected+': '+x for x in issues)
    if len(set(descriptions)) != len(ROUTES): errors.append('Duplicate descriptions')
    ns={'s':'http://www.sitemaps.org/schemas/sitemap/0.9'}
    locs=[e.text for e in ET.parse(root/'sitemap.xml').findall('s:url/s:loc',ns)]
    if locs != [BASE+r for r in ROUTES]: errors.append('Sitemap does not match all indexable routes')
    robot=(root/'robots.txt').read_text()
    if 'Sitemap: '+BASE+'sitemap.xml' not in robot: errors.append('robots sitemap missing')
    if 'Disallow: /' in robot: errors.append('robots blocks all pages')
    # Technical iframe and error routes must not compete with content pages.
    for f in ['404.html','chambre-sxsx/index.html','chambre-sxsx/editable.html']:
        if 'noindex' not in ','.join(Page((root/f).read_text()).meta.get('robots',[])): errors.append(f+' needs noindex')
    return {'scope':'static technical checks; not a ranking, WCAG or rich-results guarantee','pages':pages,'errors':errors,'passed':not errors}

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('root', nargs='?', default=str(ROOT/'dist'));parser.add_argument('--output');args=parser.parse_args()
    result=audit(Path(args.root))
    if args.output:
        dest=Path(args.output);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'pages':len(result['pages']),'passed':result['passed'],'errors':result['errors']},ensure_ascii=False))
    sys.exit(not result['passed'])
