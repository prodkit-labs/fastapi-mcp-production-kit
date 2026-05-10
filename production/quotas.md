# Quotas

The local demo uses an in-memory quota store so behavior is deterministic in
tests. It is suitable for quickstart validation, not multi-process production.

Production quota stores should account for:

- subject and tool dimensions
- reset windows
- concurrency
- retries
- incident override procedures
- auditability of quota changes
