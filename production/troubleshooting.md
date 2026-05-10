# Troubleshooting

## Missing Token

Check that the request includes `Authorization: Bearer <token>`.

## Missing Scope

Compare the tool scope in `production/scopes.md` with the scopes in the demo
token.

## Quota Exhausted

Reset local state by restarting the process, or change `MCP_QUOTA_LIMIT` for the
demo.

## URL Not Allowed

Use one of the reviewed safe page fixtures or add a reviewed fixture before
calling `fetch_allowed_page`.
