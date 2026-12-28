import json
import sqlite3
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from app import Handler
from workflow_agent.agent import DATA, execute, open_source

class IntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        cls.url='http://127.0.0.1:'+str(cls.server.server_port)
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.server.server_close();cls.thread.join()
    def request(self,path,body=None):
        req=Request(self.url+path,data=None if body is None else json.dumps(body).encode(),headers={'Content-Type':'application/json'})
        with urlopen(req,timeout=5) as r:return json.load(r)
    def test_http_health(self):self.assertEqual(self.request('/health')['status'],'ok')
    def test_http_metrics(self):self.assertEqual(self.request('/metrics')['sessions'],600)
    def test_http_knowledge(self):
        r=self.request('/knowledge',{'question':'How do I report a temperature excursion?','role':'operations'})
        self.assertEqual(r['sources'],['QA-02'])
    def test_http_workflow(self):
        r=self.request('/workflow',{'question':'Find LOT-100','role':'operations'})
        self.assertEqual(r['data'][0]['lot_id'],'LOT-100')
    def test_invalid_request(self):
        with self.assertRaises(HTTPError) as c:self.request('/workflow',{'question':123})
        self.assertEqual(c.exception.code,400)
    def test_no_writes(self):
        before=DATA.read_bytes()
        self.assertEqual(execute('release LOT-101')['status'],'blocked')
        self.assertEqual(DATA.read_bytes(),before)
        con=open_source()
        try:
            with self.assertRaises(sqlite3.OperationalError):con.execute("DELETE FROM inventory")
        finally:con.close()
    def test_filtered_metrics(self):
        r=self.request('/metrics?department=Operations&week=1');self.assertEqual(r['eligible_users'],20);self.assertEqual(len(r['weekly_trend']),1)
    def test_draft_unsubmitted(self):
        r=self.request('/workflow',{'question':'Draft review for LOT-101','role':'operations'});self.assertEqual(r['status'],'approval_required');self.assertFalse(r['data']['submitted'])
    def test_unknown_role(self):
        self.assertEqual(self.request('/workflow',{'question':'inventory','role':'unknown'})['status'],'denied')
