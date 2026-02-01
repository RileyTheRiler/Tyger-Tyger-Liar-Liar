## 2024-05-23 - Hardcoded Flask Secret Key
**Vulnerability:** Found a hardcoded `SECRET_KEY` ('tyger_tyger_secret') in `web/server.py`.
**Learning:** Hardcoded secrets in source control are a persistent risk, even in local-first apps, as they can be blindly copied into production.
**Prevention:** Always use environment variables or random generation for secrets. Added `secrets.token_hex(32)` as a secure fallback.

## 2024-05-24 - Unauthenticated Shutdown Endpoint
**Vulnerability:** The `/api/shutdown` endpoint in `server.py` allowed unauthenticated termination of the server process via a simple POST request.
**Learning:** Convenience features for local development (like a remote shutdown button) can become critical DoS vulnerabilities if the application is deployed or exposed on a network interface (0.0.0.0).
**Prevention:** Removed the endpoint entirely. Server lifecycle should be managed by the infrastructure (systemd, Docker, user), not the application itself.

## 2024-05-25 - Path Traversal in Save Export
**Vulnerability:** The `SaveSystem.export_save` method accepted an arbitrary path from user input, allowing writing to any file the process had access to (Arbitrary File Write).
**Learning:** Accepting raw file paths from user input without validation or confinement to a specific directory is a critical vulnerability. It bypasses OS-level access controls if the process runs with high privileges.
**Prevention:** Enforce strict filename validation (e.g., `os.path.basename`) and confine writes to a dedicated directory using `os.path.join`.

## 2024-05-25 - Data Corruption via Double Write
**Vulnerability:** The `SaveSystem.save_game` method called `json.dump` twice consecutively on the same file handle, resulting in a corrupted file with two concatenated JSON objects.
**Learning:** This prevented `load_game` from working, which masked the security vulnerability during initial reproduction attempts (because `export_save` relies on `load_game`). Broken functionality can sometimes hide security flaws.
**Prevention:** Ensure file operations are atomic or single-pass. Verify file contents in tests, not just success return codes.
