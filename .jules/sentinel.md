## 2024-05-23 - Hardcoded Flask Secret Key
**Vulnerability:** Found a hardcoded `SECRET_KEY` ('tyger_tyger_secret') in `web/server.py`.
**Learning:** Hardcoded secrets in source control are a persistent risk, even in local-first apps, as they can be blindly copied into production.
**Prevention:** Always use environment variables or random generation for secrets. Added `secrets.token_hex(32)` as a secure fallback.

## 2024-05-24 - Unauthenticated Shutdown Endpoint
**Vulnerability:** The `/api/shutdown` endpoint in `server.py` allowed unauthenticated termination of the server process via a simple POST request.
**Learning:** Convenience features for local development (like a remote shutdown button) can become critical DoS vulnerabilities if the application is deployed or exposed on a network interface (0.0.0.0).
**Prevention:** Removed the endpoint entirely. Server lifecycle should be managed by the infrastructure (systemd, Docker, user), not the application itself.

## 2024-05-24 - Arbitrary File Write via Export
**Vulnerability:** The `SaveSystem.export_save` method accepted an arbitrary file path, allowing users (via the debug console) to overwrite any file on the system (e.g., source code, config).
**Learning:** Accepting user-provided file paths for writes is inherently dangerous. "Validation" via blacklisting (checking for `..`) is often insufficient or buggy.
**Prevention:** Treat user input as a *filename* only, sanitize it (e.g., `os.path.basename`), and enforce writing to a specific, isolated directory.
