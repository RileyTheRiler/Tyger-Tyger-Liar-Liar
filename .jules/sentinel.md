# Sentinel's Journal

## 2024-05-24 - Path Traversal in Export
**Vulnerability:** Arbitrary file write via `export_save` in debug mode.
**Learning:** Helper functions intended for dev/debug (like `export_save`) are often overlooked in security reviews but can become critical if debug modes are easily triggered in production.
**Prevention:** Always assume file paths from any source (even internal debug commands) are malicious. Use `os.path.basename` and enforce restricted directories.

## 2024-05-24 - Double JSON Dump
**Vulnerability:** Data corruption via redundant serialization.
**Learning:** Copy-paste errors in serialization code can lead to subtle bugs that mask security vulnerabilities (e.g. failing to load a file prevented the exploit verification initially).
**Prevention:** Unit tests should verify the *validity* of the output format, not just that "it ran without error".
