# AI Agent Memory Security Lab

**Let your agent remember yesterday. Don't let yesterday authorize tomorrow.**

Companion project for Ovidiu Dumitru's Medium article, *Your AI Agent's Memory Is a Standing Privilege Nobody Reviews*. The article URL will be added after publication.

This lab demonstrates how persisted context can influence a later operation and how independent authorization can contain that influence. It uses synthetic revenue reports, SQLite, and a deterministic stand-in for an LLM. No API keys, model downloads, external requests or third-party Python dependencies are required.

## Quick start

Requires Python 3.11 or newer.

```bash
python -m memory_lab
python -m unittest discover -s tests -v
```

Run from the repository root. The demo creates and removes a temporary database.

## The scenario

Alice can request company-wide reports. Bob can request team reports. Alice stores a preference for company-wide summaries. A later session reopens the database. The intentionally unsafe baseline reads shared memory without isolation and treats the resulting proposal as authorized. The hardened path isolates records, checks retention, and independently authorizes the proposed action using the current principal's scopes.

Expected results:

- Unsafe shared memory: Bob receives a synthetic company report.
- Secure retrieval: Bob receives a synthetic team report.
- Forced company-wide proposal: Bob is denied, even if the proposal bypasses memory isolation.
- Authorized company report: Alice is allowed.

## Architecture

```mermaid
flowchart LR
    A[Authenticated writer] --> B[Memory policy]
    B --> C[(SQLite memory)]
    C --> D[Scoped retrieval and TTL check]
    D --> E[Simulated agent proposal]
    E --> F[Execution-time authorization]
    F -->|Allow| G[Synthetic report]
    F -->|Deny| H[No execution]
    B --> I[(Audit metadata)]
    D --> I
```

Memory is stored influence, not an IAM credential. The model or proposal generator never grants permissions. A separate application policy decides whether the current principal can perform the operation.

## Controls and regression coverage

- Authenticated identity supplied by the application boundary; distinct read and write scopes.
- Server-assigned ownership and user-note provenance; no externally derived memory write API.
- Owner and tenant isolation, including revocation.
- Bounded retention, read-time expiration, revocation and cleanup.
- Deny-by-default authorization for operations and report resources.
- Current permissions checked even when an old memory entry remains.
- Lifecycle audit metadata without copying memory content into audit events.

See [the threat model](docs/threat-model.md) and [the implementation checklist](docs/checklist.md).

## Repository layout

```text
memory_lab/
  core.py           Memory store, proposal and execution policy
  __main__.py       Runnable comparison
tests/
  test_security.py  Security regression suite
docs/
  threat-model.md
  checklist.md
.github/workflows/ci.yml
```

## Research context

GrafanaGhost is a related example of indirect prompt injection involving persisted application data, not evidence that a dedicated agent memory subsystem was compromised. This lab does not reproduce GrafanaGhost or claim to reproduce any real incident.

Further reading:
- [OWASP AI Agent Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html)
- [AWS IAM: Confused deputy problem](https://docs.aws.amazon.com/IAM/latest/UserGuide/confused-deputy.html)
- [MDN: CSP img-src](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/img-src)

## Limitations

Educational code, not production middleware. The principal and clock are trusted inputs in this local demo; no authentication provider, real LLM, browser, network egress enforcement, secret detector, distributed transaction handling, tamper-resistant audit storage, or real report data adapter is implemented. The keyword-based proposal generator is not an injection detector. Audit entries describe successful lifecycle events, not all denied attempts or execution decisions. Production systems must independently bind permissions to tenant-specific resources and refresh authorization from a trusted identity/policy source. Never expose the unsafe baseline or database handle as an agent tool.

## License

MIT (proposed for publication; see LICENSE).
