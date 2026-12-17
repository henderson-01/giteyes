# Security Policy

## Supported Versions

Currently, only the latest release of `giteyes` receives security updates. 

| Version | Supported          |
| ------- | ------------------ |
| Latest  | :white_check_mark: |
| Older   | :x:                |

## Reporting a Vulnerability

giteyes is a local-only tool. It makes no network calls, never contacts a remote (partial clones are rejected, since Git would otherwise fetch missing data), and handles no credentials. Reports should focus on how it reads local repositories or displays terminal output.

Please do **not** report security vulnerabilities through public GitHub issues. 

Instead, we use GitHub's built-in Private Vulnerability Reporting framework to securely discuss and fix vulnerabilities. To report a vulnerability:

1. Go to the **Security** tab of this repository.
2. Click on **Advisories** in the left sidebar.
3. Click the **Report a vulnerability** button.
4. Provide a descriptive report, including steps to reproduce the issue.

The maintainers will review your report privately, verify the vulnerability, and work on a patch before public disclosure.
