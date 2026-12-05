# Security Policy

## Reporting a vulnerability

Please do not publish API keys, access tokens, passwords, or other credentials in issues or pull requests.

If you find a security problem, contact the repository owner privately through GitHub's private vulnerability reporting feature, if enabled. If that feature is unavailable, contact the owner through their GitHub profile and include only the minimum information needed to describe the issue.

## Secrets and research data

- Keep API keys and provider credentials in GitHub Actions Secrets or an external secret manager.
- Never commit credentials, private keys, personal access tokens, or private account data.
- Rotate any credential that may have been exposed, even if the exposure was brief.
- Before publishing experiment outputs, check that they do not contain private personal information or credentials.
