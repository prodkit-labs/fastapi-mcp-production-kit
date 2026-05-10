# Provider Fallback

Fallback should be a recorded decision, not an invisible retry loop.

Record:

- primary provider
- status
- error class
- whether retry is allowed
- selected fallback provider

The initial helper uses local stub records only. When adding real providers,
document which behavior is measured, estimated, or not tested.
