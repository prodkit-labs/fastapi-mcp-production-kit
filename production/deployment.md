# Deployment

Start local:

```bash
uvicorn prodkit_mcp.app:app --reload
```

Before remote deployment:

- replace local token secrets
- use durable quota storage
- route audit events to durable logs
- configure network egress policy
- expose health checks
- run the public boundary scan
- verify quickstart commands from a clean checkout
