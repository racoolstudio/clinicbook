# Security Policy

## Supported Versions
Only the latest code on the `main` branch receive security fixes.

## Reporting a vulnerability 

Please do not report security vulnerabilities in public issues or pull requests.

Email **security@example.com** with:

- a description of the issue and its impact
- steps to reproduce, or a proof of concept
- the affected endpoint, file or dependency

We aim to acknowledge reports within 3 business days and to share a fix timeline within 10 business days. Please give us reasonable chance
to fix the issue before disclosing it publicly. 

## How this repository is protected 
- *CodeQL* (`security-extended` queries) scans every push and pull request
- **Dependabot** alerts and security updates watch `requirements.txt` and `requirements-dev.txt` for vulnerable dependencies.
- **Secret scanning** with push protection is enabled.
- The `protect-main` ruleset requires a pull request, passing tests and CodeQL results with non new high-severity alerts before merging.
