"""The regression exposed by Lighthouse: every srcset candidate needs /portfolio/."""
from pathlib import Path
import subprocess,tempfile,unittest,re
ROOT=Path(__file__).resolve().parents[1]
class BuildTests(unittest.TestCase):
    def test_responsive_images_keep_project_prefix(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/'portfolio'
            subprocess.run(['python',str(ROOT/'tools/build-github-pages.py'),str(out)],check=True,capture_output=True)
            count=0
            for file in out.rglob('*.html'):
                for value in re.findall(r'\bsrcset="([^"]*)"',file.read_text()):
                    for item in value.split(','):
                        if not item.strip():continue
                        url=item.strip().split()[0]
                        if url.startswith('/') and not url.startswith('//'):
                            self.assertTrue(url.startswith('/portfolio/'),(file,url))
                            self.assertTrue((out/url.removeprefix('/portfolio/').split('?')[0]).is_file(),(file,url));count+=1
            self.assertGreater(count,50)
