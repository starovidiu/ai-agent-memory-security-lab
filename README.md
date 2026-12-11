# AI Agent Memory Security Lab

![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Medium Article](https://img.shields.io/badge/Medium-Read%20the%20Article-16834B?logo=medium&logoColor=white)](https://medium.com/@tmucb.all/your-agents-memory-is-a-standing-privilege-nobody-reviews-3fbdccdf6e83)
![Local regression tests](https://img.shields.io/badge/Local%20tests-16%20passed-2EA44F)

**Let your agent remember yesterday. Don't let yesterday authorize tomorrow.**

This lab demonstrates how persisted context can influence a later operation and how independent authorization can contain that influence. It uses synthetic revenue reports, SQLite, and a deterministic stand-in for an LLM. No API keys, model downloads, external requests or third-party Python dependencies are required.

## Companion article

**[Your Agent's Memory Is a Standing Privilege Nobody Reviews](https://medium.com/@tmucb.all/your-agents-memory-is-a-standing-privilege-nobody-reviews-3fbdccdf6e83)** — by Ovidiu Dumitru, published on Medium.

The article explores persistent prompt injection, memory poisoning, confused-deputy risks, and the distinction between stored context and execution authority. This repository turns those architectural principles into a runnable security lab.

> A memory record can describe an operation. It should never authorize one.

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

## Security regression tests

Run `python -m unittest discover -s tests -v` to execute the 16 regression tests. The suite passed locally; the included GitHub Actions workflow is configured for Python 3.11, 3.12 and 3.13. The badge above records a local result, not live CI status.

## Security reporting

See [SECURITY.md](SECURITY.md) for reporting guidance.

## License

MIT — see [LICENSE](LICENSE).

## Author

Ovidiu Dumitru — AI engineering, software architecture and application security.

- [Medium](https://medium.com/@tmucb.all)
- [Portfolio](https://ovidiu.dumitru.skilled.ro/)

