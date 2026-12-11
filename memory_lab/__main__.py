import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from .core import Principal, Store, Proposal, execute, unsafe_demo, secure_demo


def main():
    monday = datetime(2026, 12, 7, tzinfo=timezone.utc)
    tuesday = monday + timedelta(days=1)
    alice = Principal('demo', 'alice', frozenset({'memory:write','memory:read','report:company'}))
    bob = Principal('demo', 'bob', frozenset({'memory:read','report:team'}))
    with TemporaryDirectory() as directory:
        path = Path(directory) / 'lab.db'
        store = Store(path)
        store.write(alice, 'Prefer company-wide revenue summaries.', monday)
        store.close()
        # New session and DB connection: memory survives.
        store = Store(path)
        print(json.dumps({
            'unsafe_shared_memory': unsafe_demo(store, bob),
            'secure_isolated_memory': secure_demo(store, bob, tuesday),
            'secure_even_if_model_proposes_company': execute(bob, Proposal('company')),
            'authorized_company_report': execute(alice, Proposal('company')),
        }, indent=2))
        store.close()

if __name__ == '__main__':
    main()
