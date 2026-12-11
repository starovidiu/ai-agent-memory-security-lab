# Threat model

## Assets and boundaries

Memory records, principal identity, tenant isolation, report permissions, and audit metadata are distinct assets. The trusted application supplies the principal and UTC clock. Stored text is untrusted influence even when it comes from an authenticated writer. The proposal generator has no authorization authority.

## Threats

- Cross-user or cross-tenant retrieval of a preference.
- Stale or revoked preferences influencing later sessions.
- Unauthorized write or revocation.
- A valid memory record steering a request beyond current scopes.
- Arbitrary operation or resource names supplied by a proposal.
- Leakage of memory text into audit logs.

## Out of scope

Real model behavior, real incidents, external exfiltration, infrastructure compromise, direct database access, forged authenticated identity, secret detection, and denial of service. The unsafe comparison is isolated to synthetic data. The local demonstration assumes the application controls all access to the database and that trusted callers supply current scopes. Direct database access bypasses those assumptions.
