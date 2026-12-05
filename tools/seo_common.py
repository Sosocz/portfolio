"""Small, dependency-free HTML reader shared by audits and public captures."""
from html.parser import HTMLParser
from urllib.parse import urljoin

BASE = 'https://sosocz.github.io/portfolio/'
ROUTES = ['', 'off-track/', 'on-track/', 'projets/', 'calendar/', 'mentions-legales/',
          'cliptw-studio/', 'cliptw-studio/conditions/', 'cliptw-studio/confidentialite/']

class Page(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.meta = {}; self.canonical = []; self.headings = []; self.links = []
        self.schemas = []; self.title = ''; self.text = []; self.lang = ''
        self._head = False; self._heading = None; self._title = False; self._ld = False; self._script = 0
        self.feed(source)
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'head': self._head = True
        if tag == 'html': self.lang = a.get('lang', '')
        if tag == 'meta': self.meta.setdefault(a.get('name', a.get('property', '')), []).append(a.get('content', ''))
        if tag == 'link' and a.get('rel') == 'canonical': self.canonical.append(a.get('href', ''))
        if tag == 'a' and a.get('href'): self.links.append(a['href'])
        if tag == 'title' and self._head: self._title = True
        if tag in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
            self.headings.append([int(tag[1]), '']); self._heading = len(self.headings)-1
        if tag in ['script', 'style']:
            self._script += 1
            if a.get('type') == 'application/ld+json': self.schemas.append(''); self._ld = True
    def handle_endtag(self, tag):
        if tag == 'head': self._head = False
        if tag == 'title': self._title = False
        if tag in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']: self._heading = None
        if tag in ['script', 'style']: self._script = max(0, self._script-1); self._ld = False
    def handle_data(self, data):
        if self._ld: self.schemas[-1] += data
        if self._script: return
        if self._title: self.title += data
        else: self.text.append(data)
        if self._heading is not None: self.headings[self._heading][1] += data
    @property
    def visible_text(self): return ' '.join(' '.join(self.text).split())
    def absolute_links(self, url): return sorted(set(urljoin(url, x) for x in self.links))
