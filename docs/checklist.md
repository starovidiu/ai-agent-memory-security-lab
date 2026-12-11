# Production implementation checklist

- [ ] Authenticate callers and derive identity server-side.
- [ ] Define separate write, read, modify, revoke and administrative policies.
- [ ] Separate user notes from externally derived content; validate source metadata.
- [ ] Enforce tenant and owner isolation in every query.
- [ ] Reject expired/revoked records at retrieval; invalidate caches and derived summaries.
- [ ] Keep raw credentials out of memory; use scoped secret references where necessary.
- [ ] Re-authorize tool calls with the current principal, resource, operation and destination.
- [ ] Require action-specific approval when policy requires it.
- [ ] Apply browser CSP and independent server/tool egress restrictions.
- [ ] Record lifecycle and authorization events without sensitive payloads.
- [ ] Protect audit storage, review retention and access on a risk-based schedule.
- [ ] Test cross-session poisoning, permission changes, isolation, expiry and denial paths.

The local lab implements only a subset. See README limitations before adapting it.
