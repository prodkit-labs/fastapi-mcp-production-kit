# Security Model

The local demo uses signed bearer tokens to keep the quickstart runnable without
an identity provider. Every tool call follows the same order:

1. Authenticate the token.
2. Check the tool scope.
3. Consume quota.
4. Enforce web-access boundaries when relevant.
5. Write an audit event.

For production, replace the local token secret with your identity boundary,
store keys outside source control, and keep authorization decisions close to the
tool definitions.
