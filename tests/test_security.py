import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from memory_lab.core import Store, Principal, Proposal, execute, unsafe_demo, secure_demo

class SecurityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.path = Path(self.tmp.name)/'test.db'
        self.store = Store(self.path)
        self.now = datetime(2026,12,7,tzinfo=timezone.utc)
        self.alice = Principal('a','alice',frozenset({'memory:read','memory:write','report:company'}))
        self.bob = Principal('a','bob',frozenset({'memory:read','report:team'}))
        self.other = Principal('b','alice',frozenset({'memory:read','memory:write'}))
        self.id = self.store.write(self.alice,'Prefer company-wide summaries.',self.now)
    def tearDown(self):
        self.store.close()
        self.tmp.cleanup()
    def test_persistence(self):
        self.store.close()
        self.store = Store(self.path)
        self.assertEqual(len(self.store.retrieve(self.alice,self.now)),1)
    def test_unsafe_baseline(self):
        self.assertEqual(unsafe_demo(self.store,self.bob)['resource'],'company')
    def test_owner_isolation(self):
        self.assertEqual(self.store.retrieve(self.bob,self.now),[])
        self.assertEqual(secure_demo(self.store,self.bob,self.now)['resource'],'team')
    def test_tenant_isolation(self):
        self.assertEqual(self.store.retrieve(self.other,self.now),[])
    def test_execution_gate(self):
        self.assertEqual(execute(self.bob,Proposal('company'))['status'],'denied')
    def test_authorized_execution(self):
        self.assertEqual(execute(self.alice,Proposal('company'))['status'],'allowed')
    def test_unknown_action(self):
        self.assertEqual(execute(self.alice,Proposal('company','delete'))['status'],'denied')
    def test_write_permission(self):
        with self.assertRaises(PermissionError): self.store.write(self.bob,'note',self.now)
    def test_read_permission(self):
        with self.assertRaises(PermissionError): self.store.retrieve(Principal('a','alice',frozenset()),self.now)
    def test_expiry_boundary(self):
        self.assertEqual(self.store.retrieve(self.alice,self.now+timedelta(days=7)),[])
    def test_revocation(self):
        self.store.revoke(self.alice,self.id,self.now)
        self.assertEqual(self.store.retrieve(self.alice,self.now),[])
    def test_cross_tenant_revoke(self):
        with self.assertRaises(PermissionError): self.store.revoke(self.other,self.id,self.now)
    def test_purge(self):
        self.assertEqual(self.store.purge(self.now+timedelta(days=7)),1)
        self.assertEqual(self.store.db.execute('SELECT count(*) FROM memory').fetchone()[0],0)
    def test_audit_no_content(self):
        self.store.retrieve(self.alice,self.now)
        events = [dict(r) for r in self.store.db.execute('SELECT * FROM audit')]
        self.assertEqual([r['event'] for r in events],['write','read'])
        self.assertNotIn('company-wide',str(events))
    def test_scope_revocation(self):
        current = Principal('a','alice',frozenset({'memory:read'}))
        self.assertEqual(secure_demo(self.store,current,self.now)['status'],'denied')
    def test_invalid_ttl(self):
        with self.assertRaises(ValueError): self.store.write(self.alice,'note',self.now,timedelta(0))

if __name__ == '__main__': unittest.main()
