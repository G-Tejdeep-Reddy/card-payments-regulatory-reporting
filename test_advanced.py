import unittest,tempfile,sqlite3
from src.advanced import run,convert
class AdvancedTest(unittest.TestCase):
 def test_fx(self): self.assertEqual(convert(10000,920000),9200)
 def test_pipeline(self):
  with tempfile.TemporaryDirectory() as d:
   r=run(2000,out=d)['runs']; self.assertEqual(r[0]['false_positive'],0); self.assertEqual(r[0]['false_negative'],0); self.assertLess(r[1]['exceptions'],r[0]['exceptions']); self.assertEqual(r[1]['release'],'BLOCKED')
   with sqlite3.connect(d+'/advanced.sqlite') as c:
    self.assertEqual(c.execute('select sum(volume) from regulatory_v2').fetchone()[0],r[1]['validated_volume'])
    self.assertGreater(c.execute('select count(*) from (select txn_id from capture group by txn_id having count(*)>1)').fetchone()[0],0)
