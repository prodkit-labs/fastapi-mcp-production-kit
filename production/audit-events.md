# Audit Events

Audit events are structured records for each tool decision.

Fields:

- `timestamp`
- `request_id`
- `tool_name`
- `subject_id`
- `auth_result`
- `scope_result`
- `quota_result`
- `boundary_result`
- `outcome`
- `reason`
- `metadata`

Generate local fixtures with:

```bash
python scripts/generate_audit_fixtures.py
```

In production, write audit events to durable storage with retention, access
controls, and incident-review workflows.
