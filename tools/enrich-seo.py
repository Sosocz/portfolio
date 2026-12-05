"""Deterministic metadata enrichment; does not serialize or change body markup."""
from pathlib import Path
import hashlib, html, json, re
from datetime import datetime, timezone
from seo_common import BASE, ROUTES, Page
ROOT = Path(__file__).resolve().parents[1]
source_map = {'retrieved_at_utc': datetime.now(timezone.utc).isoformat(), 'method': 'Owner-authored pages; assertions are self-reported, not independently verified.', 'pages': {}}
for route in ROUTES:
    path = ROOT/'dist'/route/'index.html'
    text = path.read_text(); page = Page(text); url = BASE+route
    if route == 'cliptw-studio/conditions/': description = 'Conditions d’utilisation du prototype local ClipTw Studio : périmètre, autorisations, droits sur les contenus et limites techniques.'
    elif route == 'cliptw-studio/confidentialite/': description = 'Confidentialité de ClipTw Studio : données locales, services tiers, conservation, suppression et contact de l’éditeur.'
    else: description = page.meta['description'][0]
    text = re.sub(r'<meta name="description" content="[^"]*"\s*/?>', '<meta name="description" content="'+html.escape(description, quote=True)+'">', text)
    if page.schemas:
        graph = json.loads(page.schemas[0])['@graph']
        person = graph[0]
        # Avoid an unbounded tenure claim and a skills list not visible on every page.
        person.pop('description', None); person.pop('knowsAbout', None)
    else:
        graph = [
          {'@type':'Person', '@id':BASE+'#person', 'name':'Sofiane Ghazal', 'url':BASE},
          {'@type':'WebSite', '@id':BASE+'#website', 'url':BASE, 'name':'Portfolio de Sofiane Ghazal', 'inLanguage':'fr-FR', 'publisher':{'@id':BASE+'#person'}},
          {'@type':'WebPage', '@id':url+'#webpage', 'url':url, 'name':page.title, 'description':description, 'inLanguage':'fr-FR', 'isPartOf':{'@id':BASE+'#website'}, 'about':{'@id':BASE+'#person'}}]
    webpage = next(x for x in graph if x.get('@id') == url+'#webpage')
    webpage['description'] = description
    # The source page is real and retained as evidence, not an invented third-party endorsement.
    webpage['citation'] = [{'@type':'CreativeWork', 'url':url, 'name':page.title}]
    if route and not any(x.get('@type') == 'BreadcrumbList' for x in graph):
        graph.append({'@type':'BreadcrumbList','@id':url+'#breadcrumbs','itemListElement':[
          {'@type':'ListItem','position':1,'name':'Accueil','item':BASE},
          {'@type':'ListItem','position':2,'name':page.title,'item':url}]})
    data = json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False,separators=(',',':'))
    ld = '<script type="application/ld+json">'+data+'</script>'
    if page.schemas: text = re.sub(r'<script[^>]*type="application/ld\+json"[^>]*>.*?</script>',lambda _:ld,text,flags=re.S)
    else: text = text.replace('</head>', ld+'</head>')
    if 'robots' not in page.meta: text = text.replace('</head>','<meta name="robots" content="index,follow"></head>')
    social = {'og:title':page.title, 'og:description':description, 'og:type':'website', 'og:image':BASE+'assets/sofiane-og.png', 'og:image:alt':'Portfolio de Sofiane Ghazal', 'twitter:card':'summary_large_image', 'twitter:title':page.title,'twitter:description':description,'twitter:image':BASE+'assets/sofiane-og.png'}
    for key,value in social.items():
        if key not in page.meta:
            attr = 'name' if key.startswith('twitter:') else 'property'
            text = text.replace('</head>',f'<meta {attr}="{key}" content="{html.escape(value,quote=True)}"></head>')
    path.write_text(text)
    source_map['pages'][route or '/'] = {'url':url,'source_file':str(path.relative_to(ROOT)), 'title':page.title, 'h1':next(t for n,t in page.headings if n==1), 'page_description':description, 'evidence_excerpt':page.visible_text[:700], 'schema_sha256':hashlib.sha256(data.encode()).hexdigest(), 'identity_sources':[BASE,BASE+'mentions-legales/'], 'limitations':'Self-citation records the actual source; it is not external verification. No ratings, traffic, employer endorsement or credentials added.'}
(ROOT/'data/seo/schema-sources.json').write_text(json.dumps(source_map,indent=2,ensure_ascii=False)+'\n')
sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('  <url><loc>'+BASE+r+'</loc></url>\n' for r in ROUTES)+'</urlset>\n'
(ROOT/'dist/sitemap.xml').write_text(sitemap)
