# Contributing

1. Open an issue describing the threat, expected security invariant, and reproducible test case.
2. Add a regression test before changing enforcement behaviour.
3. Keep authorization deterministic and fail closed for unknown classifications or policy states.
4. Do not log full document contents, secrets, or personal data in tests or telemetry.
5. Run `pytest` and `python -m compileall -q src tests` before submitting a pull request.
6. Document false-positive/false-negative trade-offs and operational limitations for new detectors.

Security vulnerabilities should be reported privately to the repository maintainer rather than disclosed in a public issue.
