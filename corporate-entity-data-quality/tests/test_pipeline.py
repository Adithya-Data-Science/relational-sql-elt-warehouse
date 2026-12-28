import sys,tempfile,unittest,sqlite3
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pipeline import generate, run, read
class TestPipeline(unittest.TestCase):
    def test_expected_counts(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);generate(root);m=run(root)
            self.assertEqual(m,dict(incoming_rows=64,accepted_rows=54,quarantined_rows=10,clean_entities=61,inserted=1,updated=3,unchanged=50,finance_exceptions=1,net_variance_cents=500))
            self.assertEqual(m,run(root))
            self.assertTrue((root/'results/crm_audit.xlsx').is_file())
            with sqlite3.connect(root/'results/crm.sqlite') as c:
                self.assertEqual(c.execute('SELECT COUNT(*) FROM entities').fetchone()[0],61)
    def test_quarantined_preserve_master(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);generate(root);run(root)
            master={x['entity_id']:x for x in read(root/'data/master.csv')}
            after={x['entity_id']:x for x in read(root/'results/clean_entities.csv')}
            self.assertEqual(master['E0019'],after['E0019'])
            self.assertEqual(master['E0003'],after['E0003'])
            self.assertNotIn('BAD',after)
            self.assertEqual(len(read(root/'results/audit_log.csv')),64)
if __name__=='__main__':unittest.main()
