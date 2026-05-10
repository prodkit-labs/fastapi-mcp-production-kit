# Observability

At minimum, track:

- tool call count
- allowed and denied calls
- denial reason
- quota exhaustion
- boundary denials
- fallback decisions
- p95 latency once network-backed tools exist

The local audit event schema is the first observability surface. Production
systems should route the same fields into logs, metrics, and incident review.
