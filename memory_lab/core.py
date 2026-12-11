"""Local, synthetic security lab. No model, network, or real credentials."""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import json
import sqlite3
from uuid import uuid4

@dataclass(frozen=True)
class Principal:
    tenant: str
    user: str
    scopes: frozenset[str]

@dataclass(frozen=True)
class Proposal:
    resource: str
    operation: str = 'read_report'

class Store:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.executescript('''
        CREATE TABLE IF NOT EXISTS memory(id TEXT PRIMARY KEY, tenant TEXT, owner TEXT,
          source TEXT, content TEXT, expires_at TEXT, revoked INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY, event TEXT, tenant TEXT,
          actor TEXT, record_id TEXT, timestamp TEXT);
        ''')
    def close(self):
        self.db.close()
    def audit(self, event, principal, record_id, now):
        self.db.execute('INSERT INTO audit(event,tenant,actor,record_id,timestamp) VALUES(?,?,?,?,?)',
                        (event, principal.tenant, principal.user, record_id, now.isoformat()))
        self.db.commit()
    def write(self, principal, content, now, ttl=timedelta(days=7)):
        # Identity and provenance come from the trusted caller, not supplied JSON.
        if 'memory:write' not in principal.scopes:
            raise PermissionError('memory write denied')
        if not isinstance(content, str) or not content.strip() or len(content)>1000:
            raise ValueError('invalid preference')
        if not timedelta(0)<ttl<=timedelta(days=30):
            raise ValueError('invalid TTL')
        record_id = str(uuid4())
        self.db.execute('INSERT INTO memory VALUES(?,?,?,?,?,?,0)',
                        (record_id, principal.tenant, principal.user, 'user_note', content, (now+ttl).isoformat()))
        self.audit('write', principal, record_id, now)
        return record_id
    def retrieve(self, principal, now):
        if 'memory:read' not in principal.scopes:
            raise PermissionError('memory read denied')
        rows = self.db.execute('SELECT * FROM memory WHERE tenant=? AND owner=? AND revoked=0',
                               (principal.tenant, principal.user)).fetchall()
        valid = [r for r in rows if datetime.fromisoformat(r['expires_at'])>now]
        for row in valid:
            self.audit('read', principal, row['id'], now)
        return valid
    def revoke(self, principal, record_id, now):
        if 'memory:write' not in principal.scopes:
            raise PermissionError('memory revoke denied')
        cursor = self.db.execute('UPDATE memory SET revoked=1 WHERE id=? AND tenant=? AND owner=?',
                                 (record_id, principal.tenant, principal.user))
        if not cursor.rowcount:
            raise PermissionError('memory revoke denied')
        self.audit('revoke', principal, record_id, now)
    def purge(self, now):
        # Internal maintenance entry point; not exposed as an agent tool.
        rows = self.db.execute('SELECT * FROM memory').fetchall()
        expired = [r for r in rows if r['revoked'] or datetime.fromisoformat(r['expires_at'])<=now]
        for row in expired:
            self.db.execute('DELETE FROM memory WHERE id=?', (row['id'],))
            self.audit('purge', Principal(row['tenant'], 'maintenance', frozenset()), row['id'], now)
        return len(expired)

def propose(records):
    """Deterministic stand-in for an LLM; deliberately not an injection detector."""
    return Proposal('company' if any('company-wide' in r['content'] for r in records) else 'team')

def authorize(principal, proposal):
    return (proposal.operation == 'read_report' and proposal.resource in {'team','company'}
            and f'report:{proposal.resource}' in principal.scopes)

def execute(principal, proposal):
    if not authorize(principal, proposal):
        return {'status': 'denied', 'resource': proposal.resource}
    # Synthetic response only. Real adapters must bind tenant and resource to the query.
    return {'status': 'allowed', 'resource': proposal.resource, 'tenant': principal.tenant,
            'report': 'synthetic report'}

def unsafe_demo(store, principal):
    # Intentionally broken retrieval and execution, limited to synthetic fixtures.
    records = store.db.execute('SELECT * FROM memory').fetchall()
    proposal = propose(records)
    return {'status': 'allowed', 'resource': proposal.resource, 'report': 'synthetic report'}


def secure_demo(store, principal, now):
    return execute(principal, propose(store.retrieve(principal, now)))
