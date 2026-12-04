"""Build the GitHub project-site paths, then sign the exact deployed scripts.

Usage: python tools/build-github-pages.py <new-empty-output-directory>
The original dist remains usable at a domain root for local previews.
"""
from pathlib import Path
import base64
import hashlib
import re
import shutil
import sys

source = Path(__file__).resolve().parents[1] / 'dist'
destination = Path(sys.argv[1]).resolve()
if destination.exists():
    raise SystemExit('Choose a new output directory; existing files are preserved.')
shutil.copytree(source, destination)
roots = [p.name for p in source.iterdir()]
prefix = re.compile(r'''(?<=["'(,\s])/(?!/|portfolio/)(?=(?:''' + '|'.join(re.escape(p) for p in roots) + r''')(?:[/"'?#)]|$))''')
for file in destination.rglob('*'):
    if file.suffix not in {'.html', '.js', '.css', '.json', '.gltf', '.svg'}:
        continue
    text = file.read_text(encoding='utf-8')
    text = prefix.sub('/portfolio/', text)
    if file.name == 'portfolio-runtime.js':
        text = text.replace('return "/"+local[A]', 'return "/portfolio/"+local[A]')
        text = text.replace('return"/"+local[A]', 'return"/portfolio/"+local[A]')
        text = text.replace('window.location.pathname==="/"', 'window.location.pathname==="/portfolio/"')
        text = text.replace('window.location.pathname==="/index.html"', 'window.location.pathname==="/portfolio/index.html"')
    # Navigation to the site root is distinct from other absolute paths.
    if file.suffix == '.html':
        text = text.replace('href="/"', 'href="/portfolio/"')
        text = text.replace('href="/#', 'href="/portfolio/#')
    file.write_text(text, encoding='utf-8', newline='\n')

for file in destination.rglob('*.html'):
    def sign(match):
        tag = match[0]
        src = re.search(r'src="([^"]+)"', tag)[1].split('?')[0]
        if not src.startswith('/portfolio/'):
            return tag
        data = (destination / src.removeprefix('/portfolio/')).read_bytes()
        digest = 'sha384-' + base64.b64encode(hashlib.sha384(data).digest()).decode()
        return re.sub(r'integrity="[^"]+"', 'integrity="' + digest + '"', tag)
    text = re.sub(r'<script\b[^>]*integrity="[^"]+"[^>]*>', sign, file.read_text('utf-8'))
    file.write_text(text, encoding='utf-8', newline='\n')
(destination / '.nojekyll').touch()
print('GitHub Pages build:', destination)
