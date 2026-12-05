import importlib.util,json,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from seo_history import append,verify
from seo_providers import Cache,ProviderRegistry,PaidDataDisabled,paid_request
spec=importlib.util.spec_from_file_location('gaps',ROOT/'tools/seo-gaps.py');gaps=importlib.util.module_from_spec(spec);spec.loader.exec_module(gaps)

class HistoryTests(unittest.TestCase):
    def test_append_retains_previous_and_detects_edit(self):
        with tempfile.TemporaryDirectory() as d:
            first=append(d,'test',{'rank':None});original=first.read_bytes()
            append(d,'test',{'rank':3});self.assertEqual(original,first.read_bytes());self.assertEqual(verify(d)[0],2)
            event=json.loads(first.read_text());event['payload']['rank']=1;first.write_text(json.dumps(event))
            with self.assertRaises(ValueError):verify(d)
            with self.assertRaises(ValueError):append(d,'test',{})
    def test_sensitive_fields_are_refused(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):append(d,'test',{'nested':{'api_key':'test-not-a-secret'}})
    def test_paid_is_fail_closed(self):
        with self.assertRaises(PaidDataDisabled):paid_request(approved=True,budget=50)
        with self.assertRaises(PaidDataDisabled):ProviderRegistry().read('dataforseo','unused')
    def test_cache_normalizes_and_never_overwrites(self):
        with tempfile.TemporaryDirectory() as d:
            cache=Cache(d);q={'keyword':'test','country':'FR'};value={'position':None}
            cache.put('manual',q,'2026-12',value)
            self.assertEqual(value,cache.get('manual',dict(reversed(list(q.items()))),'2026-12'))
            with self.assertRaises(FileExistsError):cache.put('manual',q,'2026-12',{'position':2})
            self.assertIsNone(cache.get('manual',q,'2027-01'))
    def test_missing_data_is_not_zero(self):
        r=gaps.gaps({});self.assertIsNone(r['keyword_gaps']);self.assertIsNone(r['backlink_gaps'])
    def test_mismatched_scopes_rejected(self):
        records=[{'owner':o,'keyword':'intune','position':2,'position_metric':'serp_organic_rank','engine':engine,'country':'FR','device':'mobile','period':'2026-12','source_url':'https://example.org/export'} for o,engine in [('sofiane','google'),('other','bing')]]
        with self.assertRaises(ValueError):gaps.gaps({'keywords':records})
    def test_only_evidenced_backlinks_qualify(self):
        r=gaps.gaps({'owners_observed':['sofiane','peer'],'backlinks':[{'owner':'peer','referring_domain':'example.org','referring_page':'https://example.org/article','target_url':'https://peer.example/project','index':'live','period':'2026-12','source_url':'https://example.org/export'}]})
        self.assertEqual(len(r['backlink_gaps']),1)


class ImportTests(unittest.TestCase):
    def importer(self):
        spec=importlib.util.spec_from_file_location('ingest',ROOT/'tools/import-observations.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
    def test_import_deduplicates_and_preserves_observed_date(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d);source=folder/'export.json'
            source.write_text(json.dumps({'source_url':'https://example.org/export','observed_at':'2026-12-01T10:00:00Z','records':[{'owner':'sofiane','keyword':'example fixture','position':None,'position_metric':'average_position','engine':'google','country':'FR','device':'mobile','period':'2026-11'}]}))
            m=self.importer();m.ingest(source,'rankings',folder/'history',folder/'cache')
            result=m.ingest(source,'rankings',folder/'history',folder/'cache')
            self.assertIn('duplicate',result);self.assertEqual(verify(folder/'history')[0],1)
    def test_citation_without_response_evidence_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d);source=folder/'export.json'
            source.write_text(json.dumps({'source_url':'https://example.org/export','observed_at':'2026-12-01T10:00:00Z','records':[{'prompt':'Fixture only','model':'fixture','model_version':'test','country':'FR','response_file':str(folder/'missing.txt'),'cited_url':None}]}))
            with self.assertRaises(ValueError):self.importer().ingest(source,'ai-citations',folder/'history',folder/'cache')

class ObservationScopeTests(unittest.TestCase):
    def test_missing_own_export_is_unknown_not_zero(self):
        data={'backlinks':[{'owner':'peer','referring_domain':'example.org'}]}
        self.assertIsNone(gaps.gaps(data)['backlink_gaps'])

if __name__=='__main__':unittest.main()
