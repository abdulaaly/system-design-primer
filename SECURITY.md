# Security Policy

## Supported Versions

Security fixes and integrity patches apply to the latest release line:

| Version | Supported |
| :--- | :--- |
| `1.0.x` | Yes |
| `< 1.0.0` | No |

## Scope & Threat Model

This repository ships:
- Markdown agent skill definitions (`skills/*/SKILL.md`, `skills/*/references/*.md`, `agents/*.md`)
- Standalone Python standard-library CLI tooling (`skills/system-design-architect/scripts/estimate_capacity.py`, `benchmarks/*.py`)

The bundled Python scripts perform **local deterministic math and file validation only**—they do not make network requests, evaluate untrusted code dynamically, or store credentials.

Potential security concerns in scope include:
- Prompt-injection or unsafe command-execution patterns in skill/agent Markdown instructions
- Path traversal, unsafe deserialization, or arbitrary command execution in Python scripts or CI workflows
- Accidental exposure of secrets or sensitive metadata in repository history or releases

## Reporting a Vulnerability

**Please do not report security vulnerabilities through public GitHub issues.**

Instead, please report them privately via:
- **GitHub Security Advisories:** Open a private vulnerability report under the repository's **Security → Advisories → Report a vulnerability** tab at `https://github.com/abdulaaly/system-design-primer/security/advisories/new`.

When reporting, please include:
1. A clear description of the vulnerability and affected file(s) or script(s).
2. Steps to reproduce or a minimal proof-of-concept.
3. Potential impact and any suggested remediation.

We aim to acknowledge private reports within **72 hours** and provide a remediation plan or patch timeline within **7 days**.
