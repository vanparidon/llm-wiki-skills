# Security

These skills are intended for private markdown knowledge bases and personal data workflows.

Before publishing a fork or example output:

- Do not include raw captures, receipts, health exports, bank data, workplace notes, or private CSV ledgers.
- Do not commit `.staging/`, `.archive/`, tokens, cookies, browser profiles, or connector credentials.
- Treat AH receipt JSON and COROS exports as sensitive personal data.
- Run a privacy scan for names, local paths, account identifiers, and service-specific secrets.

The AH receipt fetch helper uses unofficial endpoints and reads a short-lived token from the environment. It does not store credentials.
