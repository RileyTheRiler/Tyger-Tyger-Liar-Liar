## 2024-05-23 - Hardcoded Flask Secret Key
**Vulnerability:** Found a hardcoded `SECRET_KEY` ('tyger_tyger_secret') in `web/server.py`.
**Learning:** Hardcoded secrets in source control are a persistent risk, even in local-first apps, as they can be blindly copied into production.
**Prevention:** Always use environment variables or random generation for secrets. Added `secrets.token_hex(32)` as a secure fallback.

## 2024-05-24 - Unauthenticated Shutdown Endpoint
**Vulnerability:** The `/api/shutdown` endpoint in `server.py` allowed unauthenticated termination of the server process via a simple POST request.
**Learning:** Convenience features for local development (like a remote shutdown button) can become critical DoS vulnerabilities if the application is deployed or exposed on a network interface (0.0.0.0).
**Prevention:** Removed the endpoint entirely. Server lifecycle should be managed by the infrastructure (systemd, Docker, user), not the application itself.

## 2026-02-04 - Path Traversal in Debug Export
**Vulnerability:** The `debugexport` command allowed writing arbitrary files via `SaveSystem.export_save`, which blindly trusted user input paths.
**Learning:** Security vulnerabilities can be masked by functional bugs (in this case, a double `json.dump` corrupting save files prevented the export function from working at all, hiding the path traversal).
**Prevention:** Always sanitize filenames using `os.path.basename` when writing to filesystem based on user input, and enforce specific export directories.
