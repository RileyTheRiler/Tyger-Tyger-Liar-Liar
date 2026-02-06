## 2024-05-23 - Hardcoded Flask Secret Key
**Vulnerability:** Found a hardcoded `SECRET_KEY` ('tyger_tyger_secret') in `web/server.py`.
**Learning:** Hardcoded secrets in source control are a persistent risk, even in local-first apps, as they can be blindly copied into production.
**Prevention:** Always use environment variables or random generation for secrets. Added `secrets.token_hex(32)` as a secure fallback.

## 2024-05-24 - Unauthenticated Shutdown Endpoint
**Vulnerability:** The `/api/shutdown` endpoint in `server.py` allowed unauthenticated termination of the server process via a simple POST request.
**Learning:** Convenience features for local development (like a remote shutdown button) can become critical DoS vulnerabilities if the application is deployed or exposed on a network interface (0.0.0.0).
**Prevention:** Removed the endpoint entirely. Server lifecycle should be managed by the infrastructure (systemd, Docker, user), not the application itself.

## 2024-05-25 - Arbitrary File Write in Save Export
**Vulnerability:** The `export_save` method allowed writing JSON data to any path writable by the process via the `debugexport` command, leading to potential arbitrary file overwrites.
**Learning:** Debug tools and "local-only" features often lack rigorous input validation, becoming critical vulnerabilities when the application is wrapped in a web interface (Flask/SocketIO) that exposes them remotely.
**Prevention:** Sanitized `output_path` using `os.path.basename` to enforce writing only to a dedicated `exports` directory, regardless of user input.
