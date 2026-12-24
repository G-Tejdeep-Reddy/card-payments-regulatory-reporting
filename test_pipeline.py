import tempfile, unittest, sqlite3
from src.run import run
class PipelineTest(unittest.TestCase):
    def test_seeded_pipeline(self):
        with tempfile.TemporaryDirectory() as d:
            m=run(10000,42,out=d)
            self.assertEqual(m['false_positive'],0); self.assertEqual(m['false_negative'],0)
            self.assertEqual(m['release_status'],'BLOCKED')
            with sqlite3.connect(d+'/payments.sqlite') as c:
                self.assertEqual(c.execute('select sum(volume) from regulatory_report').fetchone()[0],c.execute('select count(*) from curated').fetchone()[0])
                self.assertEqual(c.execute('select count(*) from curated join injected_error using(txn_id)').fetchone()[0],0)
                self.assertGreater(c.execute("select count(*) from reconciliation where result='VALID_NO_CAPTURE'").fetchone()[0],0)
                self.assertEqual(c.execute('select count(*) from curated').fetchone()[0]+m['exceptions'],m['eligible_truth'])
if __name__=='__main__': unittest.main()
