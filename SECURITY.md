# Security Policy

## Reporting a vulnerability

Please do not disclose security vulnerabilities in public issues. Contact the repository maintainer privately through GitHub to coordinate a responsible disclosure.

## Security expectations

- Never commit credentials, tokens, production telemetry, or personal data.
- Treat all incoming telemetry attributes as untrusted input.
- Apply tenant authorization before reading or writing project data.
- Redact configured sensitive attributes before persistence and logs.
- Use strong, unique secrets outside local development.
- Keep dependencies updated and review security advisories.

TraceWeaver is early-stage software and is not yet recommended for production deployment.
