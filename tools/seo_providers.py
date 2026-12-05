"""Offline provider boundary. Network billing and credential access are disabled.

A future paid adapter must implement the same read() interface, but must NOT be
activated until its billing, hostname and single-use approval flow is verified.
"""
from pathlib import Path
import hashlib, json
from seo_history import canonical, reject_secrets

class PaidDataDisabled(PermissionError): pass
class ManualJSONProvider:
    name='manual-json'
    def read(self, source):
        value=json.loads(Path(source).read_text());reject_secrets(value)
        if not isinstance(value,dict) or not value.get('source_url') or not value.get('observed_at'):
            raise ValueError('source_url and observed_at are mandatory')
        return value

class ProviderRegistry:
    def __init__(self): self.providers={'manual-json':ManualJSONProvider()}
    def register(self,name,provider):
        if name in self.providers: raise ValueError('Provider already registered')
        self.providers[name]=provider
    def read(self,name,source):
        if name not in self.providers: raise PaidDataDisabled('Paid provider disabled. No quote, credentials or network request sent.')
        return self.providers[name].read(source)

class Cache:
    """Immutable content cache keyed by provider, normalized query AND period.
    A new date range is new data. Cache hits incur no request or cost.
    """
    def __init__(self,folder): self.folder=Path(folder);self.folder.mkdir(parents=True,exist_ok=True)
    def key(self,provider,query,period): return hashlib.sha256(canonical([provider,query,period])).hexdigest()
    def get(self,provider,query,period):
        file=self.folder/(self.key(provider,query,period)+'.json')
        return json.loads(file.read_text()) if file.exists() else None
    def put(self,provider,query,period,value):
        reject_secrets(value);file=self.folder/(self.key(provider,query,period)+'.json')
        if file.exists():
            if json.loads(file.read_text()) != value: raise FileExistsError('Cannot overwrite a cached observation')
            return file
        with file.open('x') as out: json.dump(value,out,ensure_ascii=False,indent=2)
        return file

def paid_request(*args,**kwargs):
    # Fail closed even if an environment variable or an approval file exists.
    # No key is read; no estimated unit price is guessed; there is no transport.
    raise PaidDataDisabled('Budget $0. Paid adapters are not connected. Show an exact quote and obtain explicit per-request consent before implementing/activating one.')
