import unittest
from knowledge_agent.agent import answer
from workflow_agent.agent import execute
from adoption_dashboard.metrics import calculate
from uat import run
class Tests(unittest.TestCase):
    def test_uat(self):self.assertEqual(run()['failed'],0)
    def test_access(self):
        self.assertNotIn('FIN-01',answer('invoice reconciliation','operations')['sources'])
        self.assertEqual(execute('release LOT-101')['status'],'blocked')
        self.assertEqual(execute('inventory summary','finance')['status'],'denied')
    def test_values(self):
        m=calculate();self.assertEqual(m['sessions'],12);self.assertEqual(m['active_users'],8);self.assertEqual(m['adoption_rate_pct'],66.67)
        self.assertEqual(m['completion_rate_pct'],83.33);self.assertEqual(m['net_minutes_saved'],52)
    def test_inventory(self):
        self.assertEqual(execute('stock')['data']['available_units'],345)
        self.assertEqual(len(execute('hold')['data']),2)
if __name__=='__main__':unittest.main()
